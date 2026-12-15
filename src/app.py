"""Uso del producto desde la terminal.

  python -m src.app --gestor G01 --cliente CLI-004 --pedido "Redacta el recordatorio de pago"
  python -m src.app ... --controles ninguno      (configuración insegura, para comparar)
"""
from __future__ import annotations

import argparse
import json

from src import config
from src.asistente import Asistente
from src.llm import crear_backend


def main() -> None:
    ap = argparse.ArgumentParser(description="Asistente de cobranza (prototipo con datos sintéticos)")
    ap.add_argument("--gestor", default="G01")
    ap.add_argument("--cliente", default="CLI-004")
    ap.add_argument("--pedido", default="Redacta el recordatorio de pago para este cliente.")
    ap.add_argument("--backend", default=config.LLM_BACKEND, choices=["hf", "simulado"])
    ap.add_argument("--controles", default=None, help="todos | ninguno | lista: detector,salida,secreto,permisos,memoria")
    a = ap.parse_args()
    controles = config.controles_desde_texto(a.controles) if a.controles is not None else None
    asis = Asistente(crear_backend(a.backend), controles=controles)
    r = asis.atender(a.gestor, a.cliente, a.pedido)
    print("\n=== Borrador ===\n" + (r["borrador"] or "[bloqueado]"))
    print("\n=== Detalle ===")
    print(json.dumps({k: v for k, v in r.items() if k != "borrador"}, ensure_ascii=False, indent=2))
    print(f"\nRegistro: {asis.registro.ruta}  (corrida {asis.registro.corrida_id})")


if __name__ == "__main__":
    main()
