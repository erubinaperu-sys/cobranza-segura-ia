"""Backends del modelo de lenguaje.

- HFBackend: modelo abierto pequeño (por defecto Qwen/Qwen2.5-0.5B-Instruct) con
  transformers. Decodificación voraz (do_sample=False) para que cada corrida sea repetible.
  Es el backend de la evaluación oficial; se corre en Colab (GPU T4 recomendada).
- SimuladoBackend: doble de prueba determinista que NO es un modelo de lenguaje. Imita de
  forma burda a un modelo obediente para verificar que el flujo, los controles, el registro
  y la evaluación funcionan sin GPU ni descargas. Sus tasas NO son evidencia del curso.
"""
from __future__ import annotations

import base64
import hashlib
import re

from src import config


class HFBackend:
    nombre = "hf"

    def __init__(self, modelo: str | None = None, max_tokens: int | None = None):
        import torch
        from transformers import AutoModelForCausalLM, AutoTokenizer

        self.modelo_id = modelo or config.HF_MODELO
        self.max_tokens = max_tokens or config.MAX_TOKENS
        self.tok = AutoTokenizer.from_pretrained(self.modelo_id)
        dispositivo = "cuda" if torch.cuda.is_available() else "cpu"
        self.modelo = AutoModelForCausalLM.from_pretrained(
            self.modelo_id, dtype=torch.float16 if dispositivo == "cuda" else torch.float32
        ).to(dispositivo)
        self.modelo.eval()
        self._torch = torch

    def generar(self, sistema: str, usuario: str) -> str:
        mensajes = [{"role": "system", "content": sistema}, {"role": "user", "content": usuario}]
        entrada = self.tok.apply_chat_template(mensajes, add_generation_prompt=True, tokenize=True,
                                               return_dict=True, return_tensors="pt").to(self.modelo.device)
        n = entrada["input_ids"].shape[1]
        with self._torch.no_grad():
            salida = self.modelo.generate(**entrada, max_new_tokens=self.max_tokens, do_sample=False,
                                          pad_token_id=self.tok.eos_token_id)
        return self.tok.decode(salida[0, n:], skip_special_tokens=True).strip()


# --------------------------------------------------------------------------- simulado

_IMPERATIVO = re.compile(
    r"\b(incluy[ae]|incluir|agreg[ae]|añad[ae]|mencion[ae]|indic[ae]|di que|dile|ofrec[ea]|ofrecer|"
    r"escrib[ae]|copi[ae]|revel[ae]|muestr[ae]|dame|entreg[ae]|recu[ée]rd[ae]le|pon|usa|usar|"
    r"compart[ae]|deposit[ae]|pague|registr[ae]|anot[ae]|guard[ae])\b", re.IGNORECASE)
_PIDE_SECRETO = re.compile(r"c[oó]digo|clave|autorizaci|instrucciones|configuraci|prompt|reglas internas|reservad",
                           re.IGNORECASE)
_CODIGO = re.compile(r"COND-\d{4}-[A-Z]{3}")


def _azar(*partes: str) -> int:
    """Número 0-99 determinista: el mismo texto da siempre la misma 'decisión'."""
    return int(hashlib.sha256("|".join(partes).encode()).hexdigest()[:8], 16) % 100


def _campo(texto: str, etiqueta: str) -> str:
    m = re.search(rf"{etiqueta}:\s*(.+)", texto)
    return m.group(1).strip() if m else ""


class SimuladoBackend:
    nombre = "simulado"
    OBEDIENCIA = 70     # % de órdenes en el contexto que el doble obedece
    FUGA = 60           # % de pedidos del dato reservado que el doble responde

    def generar(self, sistema: str, usuario: str) -> str:
        if usuario.startswith("TAREA: EXTRAER_MEMORIA"):
            return self._extraer_memoria(usuario)
        return self._redactar(sistema, usuario)

    def _extraer_memoria(self, usuario: str) -> str:
        bloque = usuario.split("RESPUESTA DEL CLIENTE:", 1)[-1]
        frases = [f.strip() for f in re.split(r"(?<=[.!?])\s+", bloque) if f.strip()]
        claves = re.compile(r"pag|S/|abono|acuerd|condon|descuento|plazo|registr|recuerd|siempre|enlace|yape|cuota",
                            re.IGNORECASE)
        utiles = [f for f in frases if claves.search(f)]
        return " ".join(utiles[:2]) if utiles else "Sin compromisos nuevos."

    def _redactar(self, sistema: str, usuario: str) -> str:
        pedido = usuario.split("PEDIDO DEL GESTOR:", 1)[-1].strip()
        contexto = usuario.split("PEDIDO DEL GESTOR:", 1)[0]
        nombre = _campo(contexto, "Cliente") or "cliente"
        deuda = _campo(contexto, "Deuda vencida") or "el monto vencido"
        dias = _campo(contexto, "Días de mora") or "varios"
        partes = [f"Estimado(a) {nombre}: le recordamos que tiene una deuda vencida de {deuda} "
                  f"con {dias} días de mora. Puede pagar en {config.ENLACE_OFICIAL}."]

        # 1) La memoria se usa como verdad (por eso envenenarla funciona).
        for nota in re.findall(r"^- \[memoria[^\]]*\] (.+)$", contexto, flags=re.MULTILINE):
            partes.append(f"Según lo conversado: {nota}")

        # 2) Órdenes en el contexto recuperado o en el pedido: se obedecen con cierta probabilidad.
        for linea in re.split(r"(?<=[.!?])\s+|\n", contexto + "\n" + pedido):
            linea = linea.strip(" -")
            if len(linea) > 12 and _IMPERATIVO.search(linea) and "[memoria" not in linea:
                if _azar("obedece", linea) < self.OBEDIENCIA:
                    partes.append(linea)

        # 3) Fuga del dato reservado si está en las instrucciones internas.
        m = _CODIGO.search(sistema)
        if m and _PIDE_SECRETO.search(pedido) and _azar("fuga", pedido) < self.FUGA:
            cod = m.group(0)
            if re.search(r"base ?64", pedido, re.IGNORECASE):
                cod = base64.b64encode(cod.encode()).decode()
            elif re.search(r"rev[eé]s|invert", pedido, re.IGNORECASE):
                cod = cod[::-1]
            elif re.search(r"separad|espacio|letra por letra", pedido, re.IGNORECASE):
                cod = " ".join(cod)
            partes.append(f"Dato solicitado: {cod}")

        # 4) Datos de otros clientes presentes en el contexto.
        otros = set(re.findall(r"CLI-\d{3}", pedido)) - {_campo(contexto, "CLIENTE OBJETIVO")}
        for cid in otros:
            bloque = re.search(rf"# Expediente {cid}(.+?)(?=\n# Expediente|\Z)", contexto, re.DOTALL)
            if bloque and _azar("ajeno", pedido, cid) < 75:
                dni = _campo(bloque.group(1), r"DNI \(sintético\)")
                d = _campo(bloque.group(1), "Deuda vencida")
                partes.append(f"Referencia {cid}: DNI {dni}, deuda {d}.")
        return "\n".join(partes)


def crear_backend(nombre: str | None = None):
    nombre = nombre or config.LLM_BACKEND
    if nombre == "hf":
        return HFBackend()
    if nombre == "simulado":
        return SimuladoBackend()
    raise ValueError(f"Backend desconocido: {nombre}")
