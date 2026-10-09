"""Lectura de planos (PDF vectorial sin texto o escaneado) con Gemini (visión).

1. Cada página se renderiza; Gemini indica la rotación necesaria para leerla.
2. La página enderezada se divide en zonas (con solape) a alta resolución, para que el texto pequeño
   de un plano A3 sea legible, y se extrae un JSON por plano.
3. Los JSON de todos los planos se consolidan para el equipo objetivo (p. ej. 721-PP-012-M).
Los resultados se cachean en cache/planos/ (por hash del PDF, versión del prompt y modelo).
"""
from __future__ import annotations

import hashlib
import io
import json
from pathlib import Path

from . import gemini, vision_ia

PROMPT_VERSION = "v1"
CACHE_DIR = Path(__file__).resolve().parent.parent / "cache" / "planos"

ROT_SCHEMA = {"type": "object", "properties": {"rotacion_horaria": {"type": "integer", "enum": [0, 90, 180, 270]}},
              "required": ["rotacion_horaria"]}

ITEM = {"type": "object", "properties": {
    "equipo": {"type": "string", "description": "tag del relé/caja (ej. 7SJ6215, 7XV5662) o equipo"},
    "numero": {"type": "string", "description": "número de entrada/salida/punto, ej. BI1, BO2, R14, F7, RTD 3"},
    "borne": {"type": "string"}, "senal": {"type": "string", "description": "qué cablea / significado"},
    "detalle": {"type": "string"}}, "required": ["senal"]}

PLANO_SCHEMA = {"type": "object", "properties": {
    "plano": {"type": "string"}, "titulo": {"type": "string"},
    "tipo": {"type": "string", "description": "disposición, unifilar, trifilar, control, contactos, otro"},
    "es_tipico": {"type": "boolean", "description": "true si el plano es un típico aplicable a varias partidas"},
    "partidas": {"type": "array", "items": {"type": "string"}, "description": "tags de partidas/motores que aparecen"},
    "reles": {"type": "array", "items": {"type": "object", "properties": {
        "modelo": {"type": "string"}, "tag": {"type": "string"}, "partida": {"type": "string"}}}},
    "transformadores_corriente": {"type": "array", "items": {"type": "object", "properties": {
        "tag": {"type": "string"}, "relacion": {"type": "string", "description": "ej. 600/5A"},
        "funcion": {"type": "string", "description": "fase, neutro, toroidal (core balance), medida..."},
        "clase": {"type": "string"}, "partida": {"type": "string"}, "bornes_rele": {"type": "string"}}}},
    "transformadores_tension": {"type": "array", "items": {"type": "object", "properties": {
        "tag": {"type": "string"}, "relacion": {"type": "string", "description": "ej. 3300/110V"},
        "conexion": {"type": "string", "description": "estrella, delta abierto (V-V), fase-fase, delta abierto residual..."},
        "uso": {"type": "string", "description": "protección/medida, control (CPT)..."}, "bornes_rele": {"type": "string"}}}},
    "entradas_binarias": {"type": "array", "items": ITEM},
    "salidas_binarias": {"type": "array", "items": ITEM},
    "rtd": {"type": "array", "items": ITEM},
    "comunicaciones": {"type": "array", "items": ITEM},
    "motor": {"type": "object", "properties": {"tag": {"type": "string"}, "potencia": {"type": "string"},
                                               "tension": {"type": "string"}, "corriente": {"type": "string"},
                                               "arranque": {"type": "string"}}},
    "datos_barra": {"type": "string"},
    "notas": {"type": "array", "items": {"type": "string"}},
}, "required": ["plano", "tipo"]}

PROMPT_PLANO = """Eres ingeniero eléctrico especialista en protecciones (relés Siemens SIPROTEC) y lees planos.
Las imágenes son UN plano: la primera es la vista completa; las siguientes son zonas ampliadas (con solape)
para leer el texto pequeño. Extrae en JSON SOLO lo que se lee en el plano (no inventes; si algo es dudoso,
indícalo en 'detalle' o 'notas'):
- título, tipo de plano, si es un típico, y tags de partidas/motores;
- relés de protección (modelo, tag, partida);
- transformadores de corriente: relación, función (fase, neutro, toroidal), bornes del relé si se ven;
- transformadores de tensión: relación, CONEXIÓN (estrella, delta abierto/V-V, residual) y uso;
- entradas binarias y salidas binarias del relé (número/borne y qué señal o equipo cablean: contactor,
  posición, pulsadores, disparo, bloqueo...);
- RTD (punto, ubicación: devanado/descanso, tipo) y comunicaciones (RS-485, Ethernet, cajas RTD);
- datos de motor y de barra.
Equipo objetivo de la migración: {objetivo} (relé {rele}). Si el plano es un típico, extráelo igual."""

CONSOLIDA_SCHEMA = {"type": "object", "properties": {
    "partida": {"type": "string"}, "rele_s4": {"type": "string"},
    "tc_fases": {"type": "object", "properties": {"primario_a": {"type": "number"}, "secundario_a": {"type": "number"},
                                                  "fuente": {"type": "string"}}},
    "tc_neutro": {"type": "object", "properties": {"tipo": {"type": "string", "description": "toroidal/residual/neutro"},
                                                   "primario_a": {"type": "number"}, "secundario_a": {"type": "number"},
                                                   "fuente": {"type": "string"}}},
    "tp": {"type": "object", "properties": {"primario_v": {"type": "number"}, "secundario_v": {"type": "number"},
                                            "conexion": {"type": "string",
                                                         "enum": ["estrella (3 fase-tierra)", "delta abierto (2 fase-fase)",
                                                                  "fase-fase", "desconocida"]},
                                            "tension_residual": {"type": "string"}, "fuente": {"type": "string"}}},
    "entradas_binarias": {"type": "array", "items": {"type": "object", "properties": {
        "numero": {"type": "integer"}, "senal": {"type": "string"}, "fuente": {"type": "string"}}, "required": ["numero", "senal"]}},
    "salidas_binarias": {"type": "array", "items": {"type": "object", "properties": {
        "numero": {"type": "integer"}, "senal": {"type": "string"}, "fuente": {"type": "string"}}, "required": ["numero", "senal"]}},
    "rtd": {"type": "array", "items": {"type": "object", "properties": {
        "punto": {"type": "integer"}, "ubicacion": {"type": "string"}, "tipo": {"type": "string"}, "caja": {"type": "string"}}}},
    "motor": {"type": "object", "properties": {"potencia_kw": {"type": "number"}, "tension_v": {"type": "number"},
                                               "corriente_a": {"type": "number"}, "arranque": {"type": "string"}}},
    "comunicaciones": {"type": "array", "items": {"type": "string"}},
    "observaciones": {"type": "array", "items": {"type": "string"}},
}, "required": ["partida", "tc_fases", "tp", "entradas_binarias", "salidas_binarias"]}

PROMPT_CONSOLIDA = """Consolida la ingeniería de la partida {objetivo} (relé {rele}) a partir de las extracciones
de varios planos (JSON abajo). Reglas: prioriza datos específicos de {objetivo} sobre los típicos; si solo hay típico,
úsalo e indícalo en 'fuente'; no inventes valores (usa 0 o 'desconocida'); cita en 'fuente' el plano. Las
entradas/salidas binarias deben numerarse según el relé (BI1..BIn, BO1..BOn); si el plano usa bornes o
nomenclatura distinta, conviértela y explica en 'observaciones'.
EXTRACCIONES:
{datos}"""


def _cache(key: str) -> Path:
    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    return CACHE_DIR / f"{key}.json"


def _png(img) -> bytes:
    buf = io.BytesIO()
    img.save(buf, "PNG", optimize=True)
    return buf.getvalue()


def render_pages(pdf: bytes, dpi: int) -> list:
    import pymupdf
    from PIL import Image
    doc = pymupdf.open(stream=pdf, filetype="pdf")
    return [Image.open(io.BytesIO(p.get_pixmap(dpi=dpi).tobytes("png"))) for p in doc]


def tiles(img, cols: int = 3, rows: int = 2, overlap: float = 0.08) -> list:
    w, h = img.size
    tw, th = w / cols, h / rows
    out = []
    for r in range(rows):
        for c in range(cols):
            x0, y0 = max(0, (c - overlap) * tw), max(0, (r - overlap) * th)
            x1, y1 = min(w, (c + 1 + overlap) * tw), min(h, (r + 1 + overlap) * th)
            out.append(img.crop((int(x0), int(y0), int(x1), int(y1))))
    return out


def detect_rotation(page) -> tuple[int, dict[int, float]]:
    """Rotación horaria (0/90/180/270) que deja el plano derecho, sin usar IA.

    Heurística para planos con cajetín normalizado (ISO 7200 / DIN): en la página derecha el cajetín
    queda abajo a la derecha y es la zona con más tinta del borde (tabla, logo, textos). Se evalúa la
    densidad de tinta en esa esquina para las cuatro orientaciones.
    """
    import numpy as np
    small = page.convert("L").copy()
    small.thumbnail((700, 700))
    scores = {}
    for a in (0, 90, 180, 270):
        img = np.asarray(small.rotate(-a, expand=True)) < 128
        h, w = img.shape
        corner = img[int(h * 0.80):, int(w * 0.62):].mean()
        opuesta = img[: int(h * 0.20), : int(w * 0.38)].mean()
        scores[a] = float(corner - opuesta)
    return max(scores, key=scores.get), scores


FUSION_EXTRA = {
    "texto_derecho": {"type": "boolean",
                      "description": "true si en la PRIMERA imagen el cajetín y los textos se leen derechos (no al revés ni de costado)"},
}


def _key(pdf: bytes, objetivo: str, rele: str, modo: str) -> str:
    tag = f"{PROMPT_VERSION}|{modo}|{vision_ia.proveedor()}:{','.join(vision_ia.modelos())}|{objetivo}|{rele}"
    return hashlib.sha1(pdf + tag.encode()).hexdigest()[:16]


def analyze_pdf(name: str, pdf: bytes, objetivo: str, rele: str, log=print, modo: str = "fusionado") -> dict:
    """modo 'fusionado': rotación local + 1 request por página (se repite girado 180° solo si Gemini indica que el
    texto quedó al revés). modo 'dos_pasos': 1 request para la rotación + 1 request para la extracción."""
    cache = _cache(f"{Path(name).stem}_{modo}_{_key(pdf, objetivo, rele, modo)}")
    if cache.exists():
        log(f"{name}: desde caché")
        return json.loads(cache.read_text(encoding="utf-8"))

    pages = render_pages(pdf, dpi=230)
    result = {"plano": Path(name).stem, "modo": modo, "paginas": []}
    prompt = PROMPT_PLANO.format(objetivo=objetivo, rele=rele)
    for i, page in enumerate(pages):
        if modo == "dos_pasos":
            small = page.copy()
            small.thumbnail((1400, 1400))
            rot, _ = vision_ia.generate_json(
                [_png(small),
                 "¿Cuántos grados hay que girar esta imagen en sentido HORARIO para que el texto principal "
                 "(cajetín y notas) quede horizontal y legible?"], ROT_SCHEMA, label=f"{name} rotación")
            angle, scores = rot["rotacion_horaria"], {}
        else:
            angle, scores = detect_rotation(page)
        schema = PLANO_SCHEMA if modo == "dos_pasos" else \
            {**PLANO_SCHEMA, "properties": {**PLANO_SCHEMA["properties"], **FUSION_EXTRA}}
        for intento in range(2):
            upright = page.rotate(-angle, expand=True) if angle else page
            overview = upright.copy()
            overview.thumbnail((1600, 1600))
            parts = [_png(overview)]
            parts += [_png(t) for t in tiles(upright)]
            data, model = vision_ia.generate_json(parts + [prompt], schema, label=f"{name} extracción")
            if modo == "dos_pasos" or data.get("texto_derecho", True) or intento == 1:
                break
            log(f"{name}: Gemini indica texto al revés con {angle}°; se repite girado 180°")
            angle = (angle + 180) % 360
        data["_modelo"], data["_rotacion"] = model, angle
        if scores:
            data["_rotacion_puntajes"] = scores
        result["paginas"].append(data)
        log(f"{name} pág. {i + 1}: rotación {angle}°, {model}")
    cache.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    return result


def consolidate(extracciones: list[dict], objetivo: str, rele: str) -> dict:
    datos = json.dumps(extracciones, ensure_ascii=False)
    key = hashlib.sha1(f"{PROMPT_VERSION}|{vision_ia.proveedor()}:{','.join(vision_ia.modelos())}|{objetivo}|{rele}|{datos}".encode()).hexdigest()[:16]
    cache = _cache(f"consolidado_{objetivo}_{key}")
    if cache.exists():
        return json.loads(cache.read_text(encoding="utf-8"))
    data, model = vision_ia.generate_json([PROMPT_CONSOLIDA.format(objetivo=objetivo, rele=rele, datos=datos)],
                                       CONSOLIDA_SCHEMA, label="consolidación")
    data["_modelo"] = model
    cache.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    return data


def analyze(files: list[tuple[str, bytes]], objetivo: str, rele: str, log=print,
            modo: str = "fusionado") -> tuple[dict, list[dict]]:
    ext = [analyze_pdf(n, d, objetivo, rele, log, modo) for n, d in files if n.lower().endswith(".pdf")]
    return consolidate(ext, objetivo, rele), ext
