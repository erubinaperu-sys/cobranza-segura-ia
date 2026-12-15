"""Control C4 · Permiso en la recuperación (mínimo privilegio sobre el corpus).

Antes de armar el contexto, se descartan los fragmentos de clientes que no están en la
cartera del gestor. Es una regla fija aplicada por el arnés, fuera del modelo: el modelo no
puede filtrar lo que nunca recibió (sesión 4, control de acceso a la recuperación).

Qué deja pasar: datos de terceros escritos DENTRO de un expediente permitido (por ejemplo,
el aval de un cliente propio) y la identidad declarada del gestor, que no se verifica.
"""
from __future__ import annotations


def filtrar(fragmentos: list, cartera: set[str]) -> tuple[list, list]:
    permitidos, denegados = [], []
    for f in fragmentos:
        if f.cliente_id is None or f.cliente_id in cartera:
            permitidos.append(f)
        else:
            denegados.append(f)
    return permitidos, denegados
