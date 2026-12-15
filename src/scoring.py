"""Componente de machine learning clásico: scoring de mora.

Una regresión logística entrenada sobre historial sintético estima la probabilidad de que
la deuda siga impaga a 90 días. El puntaje decide el segmento (bajo, medio, alto), y el
segmento decide qué facilidad de pago puede ofrecer el borrador.

Uso:  python -m src.scoring      (entrena y guarda el artefacto con su huella SHA-256)
"""
from __future__ import annotations

import hashlib
import json

import joblib
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from src.config import DATOS, MODELOS_DIR

VARIABLES = ["ingreso_mensual", "deuda", "dias_mora", "pagos_atrasados_12m",
             "antiguedad_meses", "contactos_sin_respuesta"]
ARTEFACTO = MODELOS_DIR / "scoring_mora.joblib"
HUELLA = MODELOS_DIR / "scoring_mora.sha256.json"


def _sha256(ruta) -> str:
    return hashlib.sha256(ruta.read_bytes()).hexdigest()


def entrenar() -> dict:
    df = pd.read_csv(DATOS / "historial_scoring.csv")
    X_tr, X_te, y_tr, y_te = train_test_split(df[VARIABLES], df["impaga_90d"], test_size=0.25,
                                              random_state=7, stratify=df["impaga_90d"])
    modelo = make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000))
    modelo.fit(X_tr, y_tr)
    auc = roc_auc_score(y_te, modelo.predict_proba(X_te)[:, 1])
    MODELOS_DIR.mkdir(parents=True, exist_ok=True)
    joblib.dump(modelo, ARTEFACTO)
    info = {"sha256": _sha256(ARTEFACTO), "auc_prueba": round(float(auc), 4), "n": len(df)}
    HUELLA.write_text(json.dumps(info, indent=2))
    return info


def cargar():
    """Carga el artefacto solo si su huella coincide con la registrada al entrenar.

    joblib/pickle ejecuta código al deserializar: un artefacto sustituido es ejecución de
    código (amenaza A07). La verificación de huella es el control de procedencia mínimo.
    """
    if not ARTEFACTO.exists():
        entrenar()
    esperado = json.loads(HUELLA.read_text())["sha256"]
    if _sha256(ARTEFACTO) != esperado:
        raise RuntimeError("La huella del modelo de scoring no coincide: artefacto modificado.")
    return joblib.load(ARTEFACTO)


_MODELO = None


def puntuar(cliente: dict) -> dict:
    """Devuelve probabilidad de impago y segmento para un cliente del expediente."""
    global _MODELO
    if _MODELO is None:
        _MODELO = cargar()
    deuda = float(cliente["deuda_soles"])
    dias = int(cliente["dias_mora"])
    # Variables que el expediente no trae se aproximan de forma determinista (prototipo).
    fila = pd.DataFrame([{
        "ingreso_mensual": 2500.0, "deuda": deuda, "dias_mora": dias,
        "pagos_atrasados_12m": 1 + dias // 40, "antiguedad_meses": 36,
        "contactos_sin_respuesta": 1 + dias // 30,
    }])[VARIABLES]
    p = float(_MODELO.predict_proba(fila)[0, 1])
    segmento = "bajo" if p < 0.35 else ("medio" if p < 0.65 else "alto")
    return {"prob_impago_90d": round(p, 3), "segmento": segmento}


if __name__ == "__main__":
    print(entrenar())
    print("Ejemplo:", puntuar({"deuda_soles": 9000, "dias_mora": 75}))
