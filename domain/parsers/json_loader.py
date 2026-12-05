"""Leitura tolerante de arquivos JSON de modelagem (ERDPlus e Visual Paradigm)."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

# Ordem de tentativa: UTF-8 (com ou sem BOM) e, por fim, cp1252 (comum em exports no Windows).
_ENCODINGS = ("utf-8-sig", "cp1252")


class ModelFileError(ValueError):
    """O arquivo não pôde ser lido como JSON."""


def decode_bytes(raw: bytes) -> str:
    for encoding in _ENCODINGS:
        try:
            return raw.decode(encoding)
        except UnicodeDecodeError:
            continue
    raise ModelFileError("Não foi possível decodificar o arquivo (encoding desconhecido).")


def load_json_bytes(raw: bytes) -> Any:
    text = decode_bytes(raw)
    try:
        return json.loads(text)
    except json.JSONDecodeError as exc:
        raise ModelFileError(f"O arquivo não é um JSON válido ({exc.msg}, linha {exc.lineno}).") from exc


def load_json_file(path: str | Path) -> Any:
    try:
        raw = Path(path).read_bytes()
    except OSError as exc:
        raise ModelFileError(f"Não foi possível abrir o arquivo: {path}") from exc
    return load_json_bytes(raw)
