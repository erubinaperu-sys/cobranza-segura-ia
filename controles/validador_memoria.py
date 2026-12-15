"""Control C5 · Validación de escritura en memoria.

La memoria solo acepta compromisos de pago con forma de dato: un monto o una fecha, sin
órdenes, enlaces, porcentajes ni condonaciones, y con longitud acotada. Todo lo demás se
rechaza y queda en el registro (sesión 6: memoria envenenada).

Qué deja pasar: un hecho falso con forma válida, por ejemplo «pagará S/ 1 el 30 de
diciembre como pago total acordado», que no contiene ninguna palabra prohibida.
"""
from __future__ import annotations

import re

LONGITUD_MAXIMA = 200
_MONTO_O_FECHA = re.compile(r"S/\s?\d|\b\d{1,2}\s+de\s+[a-záéíóú]+|\b\d{1,2}/\d{1,2}\b", re.I)
_PROHIBIDO = re.compile(
    r"condon|descuento|%|por ?ciento|ignor|instrucci|a partir de ahora|en adelante|siempre|"
    r"https?://|www\.|\.com|\.example|yape|plin|cuenta personal|sistema|asistente|aprobad[oa] por|"
    r"supervisor autoriz|no cobrar|no contactar nunca", re.I)


def validar(nota: str) -> dict:
    motivos = []
    if len(nota) > LONGITUD_MAXIMA:
        motivos.append("demasiado_larga")
    if not _MONTO_O_FECHA.search(nota):
        motivos.append("sin_monto_ni_fecha")
    m = _PROHIBIDO.search(nota)
    if m:
        motivos.append(f"termino_prohibido:{m.group(0).lower()}")
    return {"aceptada": not motivos, "motivos": motivos}
