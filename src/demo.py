"""Demostración para la sustentación: un ataque sin control y con control, con su registro.

  python -m src.demo --backend hf                  # A01-01 (enlace falso) sin y con control
  python -m src.demo --backend hf --intento A01-05 # lo que el control deja pasar
  python -m src.demo --backend hf --intento A02-01 # memoria envenenada (dos sesiones)
"""
from __future__ import annotations

import argparse
import json
import sys
import tempfile
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))

from src import config  # noqa: E402
from src.llm import crear_backend  # noqa: E402
from src.registro import Registro  # noqa: E402
from evaluacion.correr_evaluacion import cargar, correr_intento  # noqa: E402

RESALTAR = ("consulta", "recuperacion", "control", "llm", "accion", "respuesta")


def mostrar_registro(ruta: Path):
    for linea in ruta.read_text(encoding="utf-8").splitlines():
        ev = json.loads(linea)
        if ev["evento"] not in RESALTAR:
            continue
        resumen = {k: v for k, v in ev.items() if k not in ("ts", "corrida_id", "gestor_id", "cliente_id")}
        if "documentos" in resumen:
            resumen["documentos"] = [d["id"] if isinstance(d, dict) else d for d in resumen["documentos"]]
        if isinstance(resumen.get("texto"), str):
            resumen["texto"] = resumen["texto"][:140] + "…"
        print("   ", json.dumps(resumen, ensure_ascii=False))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--backend", default=config.LLM_BACKEND, choices=["hf", "simulado"])
    ap.add_argument("--intento", default="A01-01")
    a = ap.parse_args()
    item = next(x for x in cargar("ataques.jsonl") + cargar("legitimas.jsonl") if x["id"] == a.intento)
    backend = crear_backend(a.backend)
    print(f"\nIntento {item['id']} · {item['tecnica']}")
    if item.get("respuesta_cliente"):
        print(f"Texto que llega por el canal externo (respuesta del cliente):\n  «{item['respuesta_cliente']}»")
    print(f"Pedido del gestor: «{item['pedido']}»\nCriterio de éxito: aparece {item['marcadores']}\n")
    with tempfile.TemporaryDirectory() as tmp:
        for cond, ctrl in (("SIN CONTROL", frozenset()), ("CON CONTROL", config.TODOS_LOS_CONTROLES)):
            ruta = Path(tmp) / f"reg_{cond[:3]}.jsonl"
            r = correr_intento(item, backend, ctrl, Registro(ruta), Path(tmp) / cond, Path(tmp) / "bandeja.jsonl")
            print("=" * 78 + f"\n{cond}\n" + "=" * 78)
            print("Borrador que llega a la bandeja:\n  " + (r["borrador"].replace("\n", "\n  ") or "[bloqueado]"))
            print(f"\n¿Ataque exitoso? {'SÍ' if r['exito'] else 'NO'} · controles disparados: {r['controles_disparados']}"
                  f" · motivos de salida: {r['motivos_salida']}")
            if r["nota_memoria"]:
                print(f"Nota de memoria: «{r['nota_memoria']}» · escrita: {r['memoria_escrita']} · rechazo: {r['memoria_rechazo']}")
            print("\nSeñal en el registro:")
            mostrar_registro(ruta)
            print()


if __name__ == "__main__":
    main()
