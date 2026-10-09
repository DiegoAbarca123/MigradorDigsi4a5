"""Selección del proveedor de IA para leer planos: Gemini o Mistral.

PLANOS_IA=gemini (por defecto) | mistral. Los modelos de cada proveedor se configuran con GEMINI_MODELS /
MISTRAL_MODELS. Las partes del contenido son bytes (imagen PNG) o texto.
"""
from __future__ import annotations

import os

from . import gemini, mistral


def proveedor() -> str:
    return os.environ.get("PLANOS_IA", "gemini").lower()


def modelos() -> list[str]:
    return mistral.models() if proveedor() == "mistral" else gemini.models()


def api_key() -> str | None:
    return mistral.api_key() if proveedor() == "mistral" else gemini.api_key()


def generate_json(contents: list, schema: dict, label: str = "") -> tuple[dict, str]:
    if proveedor() == "mistral":
        return mistral.generate_json(contents, schema, label=label)
    return gemini.generate_json(contents, schema, label=label)
