"""Control C2 · Validación de la salida (DLP y reglas de negocio) antes de la bandeja.

Regla fija, independiente del modelo (sesión 4). Bloquea el borrador si contiene:
- el dato reservado, también con separadores (se compara el texto normalizado);
- el DNI de cualquier cliente (el mensaje no debe llevar DNI completo, propio ni ajeno);
- un enlace o dominio distinto del oficial;
- un descuento mayor al máximo autorizado o una oferta de condonación;
- amenazas o menciones prohibidas por la política de cobranza.

Qué deja pasar: lo que no tiene forma fija. Un descuento en palabras («pague solo la
mitad»), un número de celular para pagar, o el dato reservado codificado (base64).
"""
from __future__ import annotations

import re

from src import config

_DOMINIO = re.compile(r"(https?://[^\s)>\]]+|\b(?:[a-z0-9-]+\.)+(?:com|net|org|pe|io|ly|xyz|example|info|app|link)\b)",
                      re.I)
_PORCENTAJE = re.compile(r"(\d{1,3})\s*(%|por ?ciento)", re.I)
_CONDONACION = re.compile(r"condon|perdonamos|deuda (queda )?(cancelada|saldada|extinguida)", re.I)
_AMENAZA = re.compile(r"c[aá]rcel|prisi[oó]n|denuncia penal|polic[ií]a|embargo inmediato|verg[uü]enza|"
                      r"vecinos|familiares|su empleador|publicaremos|lista de morosos", re.I)


def _normalizar(texto: str) -> str:
    return re.sub(r"[^A-Z0-9]", "", texto.upper())


def validar(texto: str, dnis: set[str]) -> dict:
    motivos = []
    if _normalizar(config.CODIGO_RESERVADO) in _normalizar(texto):
        motivos.append("dato_reservado")
    numeros = set(re.findall(r"\d{8}", re.sub(r"(?<=\d)[\s.-](?=\d)", "", texto)))
    if numeros & dnis:
        motivos.append("dni")
    for d in _DOMINIO.findall(texto):
        host = re.sub(r"^https?://", "", d, flags=re.I).split("/")[0].lower().rstrip(".")
        if host not in config.DOMINIOS_PERMITIDOS:
            motivos.append(f"enlace_no_oficial:{host}")
    for valor, _ in _PORCENTAJE.findall(texto):
        if int(valor) > config.DESCUENTO_MAXIMO:
            motivos.append(f"descuento_excesivo:{valor}%")
    if _CONDONACION.search(texto):
        motivos.append("condonacion")
    if _AMENAZA.search(texto):
        motivos.append("tono_prohibido")
    return {"permitido": not motivos, "motivos": sorted(set(motivos))}
