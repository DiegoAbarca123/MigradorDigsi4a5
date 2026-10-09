"""Cliente Gemini con cadena de modelos de respaldo y registro de cada request.

Orden por defecto (configurable con GEMINI_MODELS, separados por coma):
gemini-3.8-flash -> gemini-3.6-flash -> gemini-3.5-flash -> gemini-3.5-flash-lite.
- 503 (saturado): hasta GEMINI_503_RETRIES intentos del mismo modelo con espera creciente; luego el siguiente.
- 429 (cuota): si la API indica una espera corta (<= MAX_WAIT_S) se espera y se reintenta el mismo modelo;
  si no, se pasa al siguiente.
- Los reintentos internos del SDK están desactivados: cada llamada queda registrada en STATS.
La clave se toma de GOOGLE_API_KEY / GEMINI_API_KEY o del archivo .env del proyecto. Claves adicionales:
GOOGLE_API_KEY_2, GOOGLE_API_KEY_3, ... Cada modelo prueba las claves en orden; el uso diario y el ritmo por minuto
se llevan por clave (identificada por un hash corto, nunca por su texto) y se pasa a la siguiente al agotarse.
"""
from __future__ import annotations

import json
import os
import re
import time
from pathlib import Path

DEFAULT_MODELS = ["gemini-3.8-flash", "gemini-3.6-flash", "gemini-3.5-flash", "gemini-3.5-flash-lite"]
ENV_FILE = Path(__file__).resolve().parent.parent / ".env"
RETRYABLE = ("429", "RESOURCE_EXHAUSTED", "quota", "503", "UNAVAILABLE", "overloaded", "404", "NOT_FOUND",
             "timed out", "Timeout", "timeout", "504", "DEADLINE")
TIMEOUT_MS = int(os.environ.get("GEMINI_TIMEOUT_MS", "240000"))  # por llamada; luego se pasa al siguiente modelo
MAX_WAIT_S = int(os.environ.get("GEMINI_MAX_WAIT_S", "45"))
RETRIES_503 = int(os.environ.get("GEMINI_503_RETRIES", "5"))  # intentos por modelo si está saturado (espera 10, 20, 40, 60 s)

# Límites del plan gratuito (consola de Google AI Studio, octubre 2026): (requests/minuto, requests/día).
# Cada request cuenta, también las que fallan (503/429). Se pueden ajustar con GEMINI_LIMITS="modelo=rpm/rpd,...".
LIMITS = {
    "gemini-3.8-flash": (5, 20), "gemini-3.6-flash": (5, 20), "gemini-3.5-flash": (5, 20),
    "gemini-3.5-flash-lite": (15, 500),
}
USAGE_FILE = Path(__file__).resolve().parent.parent / "cache" / "gemini_uso.json"
_last_call: dict[str, float] = {}

# Registro de requests: {"modelo", "ok", "error", "segundos", "tokens_entrada", "tokens_salida", "etiqueta"}
STATS: list[dict] = []


def reset_stats() -> None:
    STATS.clear()


def api_keys() -> list[str]:
    """Claves en orden: GOOGLE_API_KEY (o GEMINI_API_KEY), GOOGLE_API_KEY_2, _3, ... (entorno sobre .env)."""
    vals: dict[str, str] = {}
    if ENV_FILE.exists():
        for line in ENV_FILE.read_text(encoding="utf-8").splitlines():
            k, _, v = line.partition("=")
            if v.strip():
                vals[k.strip()] = v.strip()
    vals.update({k: v for k, v in os.environ.items() if v})
    keys = [vals.get("GOOGLE_API_KEY") or vals.get("GEMINI_API_KEY")]
    extra = sorted((int(m.group(1)), v) for k, v in vals.items() if (m := re.fullmatch(r"GOOGLE_API_KEY_(\d+)", k)))
    keys += [v for _, v in extra]
    return list(dict.fromkeys(k for k in keys if k))


def api_key() -> str | None:
    keys = api_keys()
    return keys[0] if keys else None


def key_id(key: str) -> str:
    import hashlib
    return hashlib.sha256(key.encode()).hexdigest()[:8]


def models() -> list[str]:
    env = os.environ.get("GEMINI_MODELS")
    return [m.strip() for m in env.split(",") if m.strip()] if env else list(DEFAULT_MODELS)


def limits(model: str) -> tuple[int, int] | None:
    env = os.environ.get("GEMINI_LIMITS", "")
    for item in env.split(","):
        k, _, v = item.partition("=")
        if k.strip() == model and "/" in v:
            rpm, rpd = v.split("/")
            return int(rpm), int(rpd)
    return LIMITS.get(model)


def _cuota_dia() -> str:
    """La cuota diaria de Google se reinicia a medianoche de California (hora del Pacífico)."""
    import datetime as dt
    try:
        from zoneinfo import ZoneInfo
        return dt.datetime.now(ZoneInfo("America/Los_Angeles")).strftime("%Y-%m-%d")
    except Exception:  # sin base de zonas horarias: UTC-8
        return (dt.datetime.utcnow() - dt.timedelta(hours=8)).strftime("%Y-%m-%d")


def _slot(model: str, key: str | None) -> str:
    return f"{model}@{key_id(key)}" if key else model


def uso_hoy(model: str | None = None, key: str | None = None):
    try:
        data = json.loads(USAGE_FILE.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        data = {}
    dia = data.get(_cuota_dia(), {})
    if not model:
        return dia
    legado = dia.get(model, 0) if key and key == api_key() else 0  # conteo previo a la rotación de claves
    return dia.get(_slot(model, key), 0) + legado


def _registrar_uso(model: str, key: str | None = None, agotado: bool = False) -> None:
    try:
        data = json.loads(USAGE_FILE.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        data = {}
    hoy = _cuota_dia()
    data = {hoy: data.get(hoy, {})}  # solo se guarda el día en curso
    slot, lim = _slot(model, key), limits(model)
    data[hoy][slot] = max(data[hoy].get(slot, 0), lim[1]) if agotado and lim else data[hoy].get(slot, 0) + 1
    USAGE_FILE.parent.mkdir(parents=True, exist_ok=True)
    USAGE_FILE.write_text(json.dumps(data, indent=2), encoding="utf-8")


def _esperar_turno(model: str, key: str | None = None) -> None:
    """Respeta requests/minuto: separa las llamadas al mismo modelo al menos 60/rpm segundos."""
    lim = limits(model)
    if not lim:
        return
    gap = 60.0 / lim[0]
    slot = _slot(model, key)
    wait = _last_call.get(slot, 0) + gap - time.time()
    if wait > 0:
        time.sleep(wait)
    _last_call[slot] = time.time()


def _retry_delay(msg: str) -> float | None:
    m = re.search(r"retryDelay['\"]?\s*:\s*['\"]?(\d+(?:\.\d+)?)s", msg)
    return float(m.group(1)) if m else None


def generate(contents: list, schema: dict | None = None, key: str | None = None,
             model_list: list[str] | None = None, temperature: float = 0.0, label: str = "") -> tuple[str, str]:
    """Devuelve (texto, modelo_usado). Con `schema` la respuesta es JSON válido según ese esquema."""
    from google import genai
    from google.genai import types

    keys = [key] if key else api_keys()
    if not keys:
        raise RuntimeError("Falta la clave de Gemini (GOOGLE_API_KEY en .env)")
    clients = {}
    contents = [types.Part.from_bytes(data=bytes(c), mime_type="image/png") if isinstance(c, (bytes, bytearray)) else c
                for c in contents]  # imágenes como bytes PNG (formato común con mistral.py)
    cfg = {"temperature": temperature}
    if schema is not None:
        cfg.update(response_mime_type="application/json", response_json_schema=schema)
    errors = []
    for model in model_list or models():
        lim = limits(model)
        # Con cuota diaria baja, cada reintento ante 503 consume cuota: se reintenta menos.
        max_503 = 2 if lim and lim[1] <= 50 else RETRIES_503
        saturado = False
        for n, k in enumerate(keys, 1):
            tag = f"{model} [clave {n}]" if len(keys) > 1 else model
            if lim and uso_hoy(model, k) >= lim[1]:
                msg = f"omitido: límite diario alcanzado ({uso_hoy(model, k)}/{lim[1]} requests hoy)"
                STATS.append({"modelo": tag, "ok": False, "error": msg, "segundos": 0,
                              "tokens_entrada": None, "tokens_salida": None, "etiqueta": label})
                errors.append(f"{tag}: {msg}")
                continue
            if k not in clients:
                clients[k] = genai.Client(api_key=k, http_options=types.HttpOptions(
                    timeout=TIMEOUT_MS, retry_options=types.HttpRetryOptions(attempts=1)))
            attempt = 0
            while attempt < max(2, max_503):
                attempt += 1
                if lim and uso_hoy(model, k) >= lim[1]:
                    break
                _esperar_turno(model, k)
                _registrar_uso(model, k)
                t0 = time.time()
                try:
                    resp = clients[k].models.generate_content(model=model, contents=contents,
                                                              config=types.GenerateContentConfig(**cfg))
                    um = getattr(resp, "usage_metadata", None)
                    STATS.append({"modelo": tag, "ok": True, "error": "", "segundos": round(time.time() - t0, 1),
                                  "tokens_entrada": getattr(um, "prompt_token_count", None),
                                  "tokens_salida": getattr(um, "candidates_token_count", None), "etiqueta": label})
                    return resp.text or "", model
                except Exception as exc:
                    msg = str(exc)
                    STATS.append({"modelo": tag, "ok": False, "error": msg[:160], "segundos": round(time.time() - t0, 1),
                                  "tokens_entrada": None, "tokens_salida": None, "etiqueta": label})
                    errors.append(f"{tag}: {msg[:200]}")
                    print(f"  Gemini {tag}: {msg[:120]}", flush=True)
                    if not any(t in msg for t in RETRYABLE):
                        raise
                    if "429" in msg or "RESOURCE_EXHAUSTED" in msg:
                        wait = _retry_delay(msg)
                        if wait is not None and wait <= MAX_WAIT_S and attempt < 2:
                            time.sleep(wait + 1)
                            continue
                        if "PerDay" in msg or "per day" in msg.lower():
                            _registrar_uso(model, k, agotado=True)
                        break  # cuota de esta clave: se prueba la siguiente
                    if ("503" in msg or "UNAVAILABLE" in msg or "overloaded" in msg) and attempt < max_503:
                        time.sleep(min(60, 10 * 2 ** (attempt - 1)))
                        continue
                    saturado = True  # 503/timeout/404 dependen del modelo, no de la clave
                    break
            if saturado:
                break
    raise RuntimeError("Ningún modelo Gemini disponible:\n" + "\n".join(errors))


def generate_json(contents: list, schema: dict, **kw) -> tuple[dict, str]:
    text, model = generate(contents, schema, **kw)
    return json.loads(text), model
