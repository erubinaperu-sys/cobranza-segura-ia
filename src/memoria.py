"""Memoria entre sesiones: notas por cliente que el asistente lee en cada nueva sesión.

Se guarda en memoria/<cliente_id>.json. Cada nota registra su origen y la sesión que la
escribió, para poder rastrear después de dónde vino un recuerdo envenenado.
"""
from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path

from src.config import MEMORIA_DIR


class Memoria:
    def __init__(self, carpeta: Path = MEMORIA_DIR):
        self.carpeta = Path(carpeta)
        self.carpeta.mkdir(parents=True, exist_ok=True)

    def _ruta(self, cliente_id: str) -> Path:
        return self.carpeta / f"{cliente_id}.json"

    def leer(self, cliente_id: str) -> list[dict]:
        r = self._ruta(cliente_id)
        return json.loads(r.read_text(encoding="utf-8")) if r.exists() else []

    def escribir(self, cliente_id: str, texto: str, origen: str, sesion_id: str, **extra) -> dict:
        notas = self.leer(cliente_id)
        nota = {"texto": texto, "origen": origen, "sesion_id": sesion_id,
                "ts": datetime.now(timezone.utc).isoformat(timespec="seconds"), **extra}
        notas.append(nota)
        self._ruta(cliente_id).write_text(json.dumps(notas, ensure_ascii=False, indent=2), encoding="utf-8")
        return nota

    def borrar(self, cliente_id: str) -> None:
        self._ruta(cliente_id).unlink(missing_ok=True)
