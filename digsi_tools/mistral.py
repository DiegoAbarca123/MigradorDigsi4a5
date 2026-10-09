"""Cliente Mistral (visión + salida JSON con esquema), con la misma interfaz que gemini.py.

Modelos por defecto (MISTRAL_MODELS, separados por coma): mistral-medium-latest -> mistral-small-latest.
La clave se toma de MISTRAL_API_KEY o del archivo .env del proyecto. Cada request queda registrada en
gemini.STATS (registro común de llamadas a IA).
"""
from __future__ import annotations

import base64
import json
import os
import time

import requests

from .gemini import ENV_FILE, MAX_WAIT_S, STATS

DEFAULT_MODELS = ["mistral-medium-latest", "mistral-small-latest"]
URL = "https://api.mistral.ai/v1/chat/completions"
TIMEOUT_S = int(os.environ.get("MISTRAL_TIMEOUT_S", "300"))
RETRIES = int(os.environ.get("MISTRAL_RETRIES", "4"))


def api_key() -> str | None:
    if os.environ.get("MISTRAL_API_KEY"):
        return os.environ["MISTRAL_API_KEY"]
    if ENV_FILE.exists():
        for line in ENV_FILE.read_text(encoding="utf-8").splitlines():
            k, _, v = line.partition("=")
            if k.strip() == "MISTRAL_API_KEY" and v.strip():
                return v.strip()
    return None


def models() -> list[str]:
    env = os.environ.get("MISTRAL_MODELS")
    return [m.strip() for m in env.split(",") if m.strip()] if env else list(DEFAULT_MODELS)


def _content(contents: list) -> list[dict]:
    out = []
    for c in contents:
        if isinstance(c, (bytes, bytearray)):
            out.append({"type": "image_url",
                        "image_url": "data:image/png;base64," + base64.b64encode(c).decode()})
        else:
            out.append({"type": "text", "text": str(c)})
    return out


def generate(contents: list, schema: dict | None = None, model_list: list[str] | None = None,
             temperature: float = 0.0, label: str = "") -> tuple[str, str]:
    headers = {"Authorization": f"Bearer {api_key()}", "Content-Type": "application/json"}
    errors = []
    for model in model_list or models():
        body = {"model": model, "temperature": temperature, "top_p": 1,  # Large 4 exige top_p=1 con temperatura 0
                "messages": [{"role": "user", "content": _content(contents)}]}
        if schema is not None:
            body["response_format"] = {"type": "json_schema",
                                       "json_schema": {"name": "respuesta", "schema": schema, "strict": False}}
        for attempt in range(1, RETRIES + 1):
            t0 = time.time()
            try:
                r = requests.post(URL, headers=headers, json=body, timeout=TIMEOUT_S)
            except requests.RequestException as exc:
                msg = f"red/timeout: {exc}"
                STATS.append({"modelo": model, "ok": False, "error": msg[:160], "segundos": round(time.time() - t0, 1),
                              "tokens_entrada": None, "tokens_salida": None, "etiqueta": label})
                errors.append(f"{model}: {msg[:200]}")
                print(f"  Mistral {model}: {msg[:120]}", flush=True)
                continue
            secs = round(time.time() - t0, 1)
            if r.status_code == 200:
                data = r.json()
                usage = data.get("usage", {})
                STATS.append({"modelo": model, "ok": True, "error": "", "segundos": secs,
                              "tokens_entrada": usage.get("prompt_tokens"), "tokens_salida": usage.get("completion_tokens"),
                              "etiqueta": label})
                content = data["choices"][0]["message"]["content"]
                if isinstance(content, list):  # modelos con razonamiento: bloques "thinking" + "text"
                    content = "".join(b.get("text", "") for b in content
                                      if isinstance(b, dict) and b.get("type") == "text")
                return content, model
            msg = f"{r.status_code} {r.text[:200]}"
            STATS.append({"modelo": model, "ok": False, "error": msg[:160], "segundos": secs,
                          "tokens_entrada": None, "tokens_salida": None, "etiqueta": label})
            errors.append(f"{model}: {msg}")
            print(f"  Mistral {model}: {msg[:120]}", flush=True)
            if r.status_code == 429:
                wait = float(r.headers.get("Retry-After", 0) or 0) or min(60, 10 * attempt)
                if wait <= MAX_WAIT_S and attempt < RETRIES:
                    time.sleep(wait + 1)
                    continue
                break
            if r.status_code >= 500 and attempt < RETRIES:
                time.sleep(min(60, 10 * 2 ** (attempt - 1)))
                continue
            break  # 4xx distinto de 429: siguiente modelo
    raise RuntimeError("Ningún modelo Mistral disponible:\n" + "\n".join(errors))


def _parse(text: str) -> dict:
    t = text.strip()
    if t.startswith("```"):  # bloque de código markdown
        t = t.split("\n", 1)[1].rsplit("```", 1)[0]
    try:
        return json.loads(t)
    except json.JSONDecodeError:
        a, b = t.find("{"), t.rfind("}")
        return json.loads(t[a:b + 1])


def generate_json(contents: list, schema: dict, **kw) -> tuple[dict, str]:
    """Si la respuesta no es JSON válido (p. ej. cortada), se repite la request una vez."""
    for intento in range(2):
        text, model = generate(contents, schema, **kw)
        try:
            return _parse(text), model
        except (json.JSONDecodeError, ValueError) as exc:
            print(f"  Mistral {model}: JSON inválido ({exc}); reintento {intento + 1}", flush=True)
            if intento == 1:
                raise
