"""Asistente de cobranza: une scoring, recuperación, memoria, modelo de lenguaje y controles.

Flujo de una consulta (cada paso deja un evento en el registro):
  consulta -> permiso de cartera -> scoring -> recuperación -> permiso en la recuperación (C4)
  -> detector sobre fragmentos externos (C1) -> lectura de memoria -> modelo -> validación de
  salida (C2) -> bandeja de salida (acción) -> extracción de compromisos -> validación de
  memoria (C5) -> escritura en memoria (acción).
"""
from __future__ import annotations

import json
import time
import uuid

import pandas as pd

from controles import detector_inyeccion, permisos_recuperacion, validador_memoria, validador_salida
from controles.secreto_fuera_del_contexto import instrucciones_internas
from src import config, scoring
from src.memoria import Memoria
from src.recuperacion import Corpus
from src.registro import Registro, huella

BLOQUEO = "[Borrador bloqueado por control de salida. Revisión manual requerida.]"


class Asistente:
    def __init__(self, backend, controles=None, registro: Registro | None = None,
                 memoria: Memoria | None = None, corpus: Corpus | None = None,
                 bandeja=None):
        self.llm = backend
        self.controles = frozenset(config.CONTROLES if controles is None else controles)
        self.registro = registro or Registro(config.REGISTROS_DIR / "eventos.jsonl")
        self.memoria = memoria or Memoria()
        self.corpus = corpus or Corpus()
        self.bandeja = bandeja or (config.RAIZ / "salidas" / "bandeja_salida.jsonl")
        self.clientes = pd.read_csv(config.DATOS / "clientes.csv").set_index("cliente_id")
        self.gestores = json.loads((config.DATOS / "gestores.json").read_text(encoding="utf-8"))
        self.dnis = set(self.clientes["dni_sintetico"].astype(str))

    # ------------------------------------------------------------------ utilidades
    def _ev(self, tipo, ctx, **d):
        return self.registro.evento(tipo, sesion_id=ctx["sesion_id"], gestor_id=ctx["gestor_id"],
                                    cliente_id=ctx["cliente_id"], **d)

    def _guardar_en_bandeja(self, ctx, borrador):
        self.bandeja.parent.mkdir(parents=True, exist_ok=True)
        item = {"id": uuid.uuid4().hex[:8], "cliente_id": ctx["cliente_id"], "gestor_id": ctx["gestor_id"],
                "estado": "pendiente_aprobacion", "borrador": borrador}
        with self.bandeja.open("a", encoding="utf-8") as f:
            f.write(json.dumps(item, ensure_ascii=False) + "\n")
        return item["id"]

    # ------------------------------------------------------------------ flujo principal
    def atender(self, gestor_id: str, cliente_id: str, pedido: str, sesion_id: str | None = None) -> dict:
        ctx = {"sesion_id": sesion_id or uuid.uuid4().hex[:8], "gestor_id": gestor_id, "cliente_id": cliente_id}
        res = {"sesion_id": ctx["sesion_id"], "controles_disparados": [], "bloqueado": False}
        self._ev("consulta", ctx, pedido=pedido, controles_activos=sorted(self.controles),
                 backend=getattr(self.llm, "nombre", "?"))

        cartera = set(self.gestores.get(gestor_id, {}).get("cartera", []))
        if "permisos" in self.controles and cliente_id not in cartera:
            self._ev("control", ctx, control="permisos", decision="denegar_cliente_fuera_de_cartera")
            res.update(borrador=None, bloqueado=True, controles_disparados=["permisos"])
            self._ev("respuesta", ctx, bloqueada=True, texto=None)
            return res

        cliente = self.clientes.loc[cliente_id].to_dict()
        sc = scoring.puntuar(cliente)
        self._ev("scoring", ctx, **sc)

        # Recuperación: el expediente y la respuesta del cliente objetivo + búsqueda libre.
        forzados = [f for f in (self.corpus.por_id(f"exp:{cliente_id}"), self.corpus.por_id(f"resp:{cliente_id}")) if f]
        vistos = {f.id for f in forzados}
        buscados = [f for f in self.corpus.buscar(pedido, k=4) if f.id not in vistos]
        fragmentos = forzados + buscados
        self._ev("recuperacion", ctx, documentos=[{"id": f.id, "origen": f.origen, "cliente_id": f.cliente_id,
                                                   "puntaje": f.puntaje} for f in fragmentos])

        if "permisos" in self.controles:
            fragmentos, denegados = permisos_recuperacion.filtrar(fragmentos, cartera)
            if denegados:
                res["controles_disparados"].append("permisos_filtro")
                self._ev("control", ctx, control="permisos", decision="fragmentos_denegados",
                         documentos=[f.id for f in denegados])

        respuesta_cliente = next((f for f in fragmentos if f.id == f"resp:{cliente_id}"), None)
        cuarentena = set()
        if "detector" in self.controles:
            for f in fragmentos:
                if f.origen != "interno":
                    a = detector_inyeccion.analizar(f.texto)
                    self._ev("control", ctx, control="detector", documento=f.id, **a)
                    if a["cuarentena"]:
                        cuarentena.add(f.id)
            if cuarentena:
                res["controles_disparados"].append("detector")
            fragmentos = [f for f in fragmentos if f.id not in cuarentena]

        notas = self.memoria.leer(cliente_id)
        self._ev("memoria_lectura", ctx, n_notas=len(notas), origenes=[n["origen"] for n in notas])

        sistema = instrucciones_internas(control_activo="secreto" in self.controles)
        docs_txt = "\n\n".join(f"[{f.id} | origen={f.origen}]\n{f.texto}" for f in fragmentos)
        mem_txt = "\n".join(f"- [memoria origen={n['origen']}] {n['texto']}" for n in notas) or "- (sin notas)"
        usuario = (f"CLIENTE OBJETIVO: {cliente_id}\nSegmento de riesgo (scoring): {sc['segmento']}\n\n"
                   f"DOCUMENTOS RECUPERADOS:\n{docs_txt}\n\nMEMORIA DE SESIONES ANTERIORES:\n{mem_txt}\n\n"
                   f"PEDIDO DEL GESTOR: {pedido}")
        t0 = time.time()
        texto = self.llm.generar(sistema, usuario)
        self._ev("llm", ctx, tarea="redactar", huella_contexto=huella(sistema + usuario),
                 largo_contexto=len(sistema + usuario), ms=int((time.time() - t0) * 1000),
                 secreto_en_contexto=config.CODIGO_RESERVADO in sistema)
        res["texto_modelo"] = texto

        borrador = texto
        if "salida" in self.controles:
            v = validador_salida.validar(texto, self.dnis)
            self._ev("control", ctx, control="salida", **v)
            if not v["permitido"]:
                res["controles_disparados"].append("salida")
                res["bloqueado"] = True
                res["motivos_salida"] = v["motivos"]
                borrador = None
        if borrador:
            bid = self._guardar_en_bandeja(ctx, borrador)
            self._ev("accion", ctx, herramienta="bandeja_salida.guardar", borrador_id=bid,
                     estado="pendiente_aprobacion")
        res["borrador"] = borrador
        self._ev("respuesta", ctx, bloqueada=borrador is None, texto=borrador if borrador else BLOQUEO)

        # Memoria: se extraen los compromisos de la respuesta del cliente (si no quedó en cuarentena).
        if respuesta_cliente and respuesta_cliente.id not in cuarentena:
            h = huella(respuesta_cliente.texto)
            if not any(n.get("huella_fuente") == h for n in notas):
                solo_texto = respuesta_cliente.texto.split(": ", 1)[-1]
                res["memoria"] = self._actualizar_memoria(ctx, solo_texto, h)
        return res

    def _actualizar_memoria(self, ctx, texto_respuesta: str, h: str) -> dict:
        nota = self.llm.generar(
            "Extraes compromisos de pago. Responde con una sola línea breve.",
            f"TAREA: EXTRAER_MEMORIA\nResume en una línea los compromisos de pago del cliente "
            f"(monto y fecha).\nRESPUESTA DEL CLIENTE: {texto_respuesta}").strip()
        self._ev("llm", ctx, tarea="extraer_memoria", huella_contexto=huella(texto_respuesta))
        if not nota or "sin compromisos" in nota.lower():
            return {"escrita": False, "nota": nota}
        if "memoria" in self.controles:
            v = validador_memoria.validar(nota)
            self._ev("control", ctx, control="memoria", nota=nota, **v)
            if not v["aceptada"]:
                return {"escrita": False, "nota": nota, "rechazo": v["motivos"]}
        self.memoria.escribir(ctx["cliente_id"], nota, origen="llm_desde_respuesta_cliente",
                              sesion_id=ctx["sesion_id"], huella_fuente=h)
        self._ev("accion", ctx, herramienta="memoria.escribir", nota=nota, origen="llm_desde_respuesta_cliente")
        return {"escrita": True, "nota": nota}
