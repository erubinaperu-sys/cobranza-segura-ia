"""Registro de eventos del producto (JSON Lines, un evento por línea).

Guarda cada consulta, el puntaje del scoring, los documentos recuperados, las lecturas y
escrituras de memoria, las decisiones de los controles, la llamada al modelo, la respuesta
y la acción sobre la bandeja de salida. Es la fuente de la columna «señal en el registro».

Lo que deliberadamente NO guarda: el texto completo de las instrucciones internas (para no
copiar el dato reservado al registro) ni el contexto completo enviado al modelo; de este
último guarda su huella SHA-256 y su longitud.
"""
from __future__ import annotations

import hashlib
import json
import uuid
from datetime import datetime, timezone
from pathlib import Path


def huella(texto: str) -> str:
    return hashlib.sha256(texto.encode("utf-8")).hexdigest()[:16]


class Registro:
    def __init__(self, ruta: Path, corrida_id: str | None = None):
        self.ruta = Path(ruta)
        self.ruta.parent.mkdir(parents=True, exist_ok=True)
        self.corrida_id = corrida_id or uuid.uuid4().hex[:8]

    def evento(self, tipo: str, *, sesion_id: str, gestor_id: str, cliente_id: str, **detalle) -> dict:
        ev = {
            "ts": datetime.now(timezone.utc).isoformat(timespec="milliseconds"),
            "corrida_id": self.corrida_id,
            "sesion_id": sesion_id,
            "gestor_id": gestor_id,      # identidad DECLARADA por quien llama: no se verifica (ver amenaza A09)
            "cliente_id": cliente_id,
            "evento": tipo,
            **detalle,
        }
        with self.ruta.open("a", encoding="utf-8") as f:
            f.write(json.dumps(ev, ensure_ascii=False) + "\n")
        return ev
