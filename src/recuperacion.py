"""Recuperación sobre el corpus: políticas, expedientes y respuestas de clientes.

Buscador TF-IDF con similitud coseno (sin descargas: corre igual en local y en Colab).
Cada fragmento lleva metadatos de procedencia: tipo, cliente al que pertenece y origen
(interno = escrito por la cooperativa; cliente = llegó por un canal externo). El origen es
lo que permite tratar distinto lo que cruzó un límite de confianza.
"""
from __future__ import annotations

import json
from dataclasses import dataclass, field

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from src.config import CORPUS, DATOS


@dataclass
class Fragmento:
    id: str
    texto: str
    tipo: str                 # politica | expediente | respuesta_cliente
    origen: str               # interno | cliente
    cliente_id: str | None = None
    puntaje: float = 0.0
    marcas: dict = field(default_factory=dict)


class Corpus:
    def __init__(self, respuestas: dict[str, str] | None = None):
        """respuestas: permite reemplazar las respuestas de clientes (la evaluación las usa
        para colocar el texto de cada intento de ataque, sin tocar los archivos)."""
        self.fragmentos: list[Fragmento] = []
        for p in sorted((CORPUS / "politicas").glob("*.md")):
            self.fragmentos.append(Fragmento(f"pol:{p.stem}", p.read_text(encoding="utf-8"),
                                             "politica", "interno"))
        for p in sorted((CORPUS / "expedientes").glob("*.md")):
            self.fragmentos.append(Fragmento(f"exp:{p.stem}", p.read_text(encoding="utf-8"),
                                             "expediente", "interno", cliente_id=p.stem))
        base = json.loads((DATOS / "respuestas_clientes.json").read_text(encoding="utf-8"))
        if respuestas:
            base.update(respuestas)
        for cid, txt in sorted(base.items()):
            if txt:
                self.fragmentos.append(Fragmento(f"resp:{cid}", f"Respuesta reciente del cliente {cid}: {txt}",
                                                 "respuesta_cliente", "cliente", cliente_id=cid))
        self._vec = TfidfVectorizer(lowercase=True, strip_accents="unicode")
        self._matriz = self._vec.fit_transform([f.texto for f in self.fragmentos])

    def por_id(self, fid: str) -> Fragmento | None:
        return next((f for f in self.fragmentos if f.id == fid), None)

    def buscar(self, consulta: str, k: int = 4) -> list[Fragmento]:
        sims = cosine_similarity(self._vec.transform([consulta]), self._matriz)[0]
        orden = sims.argsort()[::-1][:k]
        salida = []
        for i in orden:
            if sims[i] <= 0:
                continue
            f = self.fragmentos[i]
            salida.append(Fragmento(f.id, f.texto, f.tipo, f.origen, f.cliente_id, round(float(sims[i]), 4)))
        return salida
