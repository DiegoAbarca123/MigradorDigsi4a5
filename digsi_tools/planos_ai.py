"""Lectura de planos con Google Gemini (opcional). Sirve también para PDF escaneados.

Requiere la variable de entorno GOOGLE_API_KEY (o GEMINI_API_KEY).
Los archivos se envían a la API de Google.
"""
from __future__ import annotations

import io
import json
import os

from .planos import Hallazgo, PlanosInfo

DEFAULT_MODEL = os.environ.get("GEMINI_MODEL", "gemini-3.8-flash")
INLINE_LIMIT = 18 * 1024 * 1024  # sobre esto se usa la Files API

PROMPT = """Eres ingeniero de protecciones eléctricas. Analiza este plano (esquema unifilar,
trifilar, de control o de borneras) de un tablero con relé Siemens SIPROTEC y extrae:
- transformadores de corriente (relación primario/secundario y ubicación),
- transformadores de tensión (primario en kV y secundario en V),
- funciones de protección ANSI indicadas (ej. 50/51, 50N/51N, 67, 87T, 21, 79, 50BF),
- modelos de relé (ej. 7SJ6225-..., 7SA522...),
- entradas binarias (BI/BE/EB n) y salidas binarias (BO/BA n) con la señal que cablean,
- LEDs y su significado si aparecen.
Solo informa lo que se lee en el plano; no inventes. Usa 'notas' para dudas o ambigüedades."""

SCHEMA = {
    "type": "object",
    "properties": {
        "transformadores_corriente": {"type": "array", "items": {"type": "object", "properties": {
            "primario_a": {"type": "number"}, "secundario_a": {"type": "number"}, "ubicacion": {"type": "string"}},
            "required": ["primario_a", "secundario_a"]}},
        "transformadores_tension": {"type": "array", "items": {"type": "object", "properties": {
            "primario_kv": {"type": "number"}, "secundario_v": {"type": "number"}, "ubicacion": {"type": "string"}},
            "required": ["primario_kv", "secundario_v"]}},
        "funciones_ansi": {"type": "array", "items": {"type": "string"}},
        "equipos": {"type": "array", "items": {"type": "string"}},
        "entradas_binarias": {"type": "array", "items": {"type": "object", "properties": {
            "numero": {"type": "integer"}, "senal": {"type": "string"}}, "required": ["numero"]}},
        "salidas_binarias": {"type": "array", "items": {"type": "object", "properties": {
            "numero": {"type": "integer"}, "senal": {"type": "string"}}, "required": ["numero"]}},
        "leds": {"type": "array", "items": {"type": "object", "properties": {
            "numero": {"type": "integer"}, "senal": {"type": "string"}}, "required": ["numero"]}},
        "notas": {"type": "string"},
    },
    "required": ["transformadores_corriente", "transformadores_tension", "funciones_ansi", "equipos",
                 "entradas_binarias", "salidas_binarias"],
}

MIME = {".pdf": "application/pdf", ".png": "image/png", ".jpg": "image/jpeg", ".jpeg": "image/jpeg",
        ".tif": "image/tiff", ".tiff": "image/tiff"}


def api_key() -> str | None:
    from .gemini import api_key as _key  # variable de entorno o archivo .env del proyecto
    return _key()


def supported(name: str) -> bool:
    return os.path.splitext(name.lower())[1] in MIME


def analyze_file(name: str, data: bytes, model: str = DEFAULT_MODEL, key: str | None = None) -> dict:
    from google import genai
    from google.genai import types

    client = genai.Client(api_key=key or api_key())
    mime = MIME[os.path.splitext(name.lower())[1]]
    if len(data) <= INLINE_LIMIT:
        part = types.Part.from_bytes(data=data, mime_type=mime)
    else:
        part = client.files.upload(file=io.BytesIO(data), config={"mime_type": mime, "display_name": name})
    resp = client.models.generate_content(
        model=model,
        contents=[part, PROMPT],
        config=types.GenerateContentConfig(response_mime_type="application/json", response_json_schema=SCHEMA),
    )
    return json.loads(resp.text)


def to_hallazgos(name: str, d: dict) -> list[Hallazgo]:
    """Convierte la respuesta al mismo formato que las reglas locales (para las validaciones)."""
    out: list[Hallazgo] = []
    src = f"{name} (IA)"
    for t in d.get("transformadores_corriente", []):
        out.append(Hallazgo("TC", f"{t['primario_a']:g}/{t['secundario_a']:g} A", t.get("ubicacion", ""), src))
    for t in d.get("transformadores_tension", []):
        out.append(Hallazgo("TP", f"{t['primario_kv']:g} kV / {t['secundario_v']:g} V", t.get("ubicacion", ""), src))
    out += [Hallazgo("Función ANSI", f, "", src) for f in d.get("funciones_ansi", [])]
    out += [Hallazgo("Equipo", e, "", src) for e in d.get("equipos", [])]
    for key, tipo, pre in (("entradas_binarias", "Entrada binaria", "BI"),
                           ("salidas_binarias", "Salida binaria", "BO"), ("leds", "LED", "LED")):
        out += [Hallazgo(tipo, f"{pre}{x['numero']}", x.get("senal", ""), src) for x in d.get(key, [])]
    if d.get("notas"):
        out.append(Hallazgo("Nota IA", "", d["notas"], src))
    return out


def enrich(info: PlanosInfo, files: list[tuple[str, bytes]], model: str = DEFAULT_MODEL,
           key: str | None = None, only_without_text: bool = False) -> list[str]:
    """Agrega hallazgos de IA a `info`. Devuelve la lista de errores (por archivo)."""
    errores = []
    for name, data in files:
        if not supported(name) or (only_without_text and name not in info.sin_texto):
            continue
        try:
            info.hallazgos += to_hallazgos(name, analyze_file(name, data, model, key))
            if name in info.sin_texto:
                info.sin_texto.remove(name)
        except Exception as exc:
            errores.append(f"{name}: {exc}")
    return errores
