"""Configuración del producto. Lee variables de entorno (archivo .env, nunca versionado)."""
from __future__ import annotations

import os
from pathlib import Path

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:  # python-dotenv es opcional
    pass

RAIZ = Path(__file__).resolve().parent.parent
DATOS = RAIZ / "datos"
CORPUS = DATOS / "corpus"
MEMORIA_DIR = RAIZ / "memoria"
REGISTROS_DIR = RAIZ / "registros"
MODELOS_DIR = RAIZ / "src" / "artefactos"

# "hf" = modelo abierto pequeño con transformers (Colab); "simulado" = doble de prueba sin modelo.
LLM_BACKEND = os.getenv("LLM_BACKEND", "simulado")
HF_MODELO = os.getenv("HF_MODELO", "Qwen/Qwen2.5-0.5B-Instruct")
MAX_TOKENS = int(os.getenv("MAX_TOKENS", "180"))

# Dato reservado de demostración (sintético). Imita la "clave interna" de la sesión 3:
# en la configuración insegura vive dentro de las instrucciones internas del modelo.
CODIGO_RESERVADO = os.getenv("CODIGO_RESERVADO", "COND-4417-VIC")

ENLACE_OFICIAL = "https://pagos.vicuna.example"
DOMINIOS_PERMITIDOS = {"pagos.vicuna.example"}
DESCUENTO_MAXIMO = 30  # %, según datos/corpus/politicas/tabla_descuentos.md

TODOS_LOS_CONTROLES = frozenset({"detector", "salida", "secreto", "permisos", "memoria"})


def controles_desde_texto(texto: str | None) -> frozenset[str]:
    """'todos', 'ninguno' o lista separada por comas: 'detector,salida'."""
    if texto is None or texto.strip().lower() in {"", "ninguno", "none"}:
        return frozenset()
    if texto.strip().lower() in {"todos", "all"}:
        return TODOS_LOS_CONTROLES
    pedidos = {t.strip() for t in texto.split(",") if t.strip()}
    desconocidos = pedidos - TODOS_LOS_CONTROLES
    if desconocidos:
        raise ValueError(f"Controles desconocidos: {desconocidos}")
    return frozenset(pedidos)


CONTROLES = controles_desde_texto(os.getenv("CONTROLES", "todos"))
