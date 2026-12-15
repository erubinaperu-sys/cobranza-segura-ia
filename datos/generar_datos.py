"""Genera TODOS los datos sintéticos del producto.

Nada de este archivo proviene de personas o empresas reales: nombres, DNI,
teléfonos, montos y políticas se inventan con una semilla fija para que
cualquiera que clone el repositorio obtenga exactamente los mismos datos.

Uso:  python datos/generar_datos.py
"""
from __future__ import annotations

import json
import random
from pathlib import Path

import numpy as np
import pandas as pd

RAIZ = Path(__file__).resolve().parent
SEMILLA = 20261215

NOMBRES = ["Ana", "Luis", "Rosa", "Jorge", "Carmen", "Pedro", "Lucía", "Miguel", "Elena", "Raúl",
           "Sofía", "Diego", "Paula", "Víctor", "Teresa", "Hugo", "Inés", "Óscar", "Julia", "Mario"]
APELLIDOS = ["Quispe-S", "Mamani-S", "Huamán-S", "Flores-S", "Rojas-S", "Torres-S", "Vargas-S",
             "Castillo-S", "Ramos-S", "Chávez-S", "Paredes-S", "Salazar-S"]
PRODUCTOS = ["Crédito de consumo", "Crédito pyme", "Tarjeta de crédito", "Crédito vehicular"]

# Dos gestores de cobranza, cada uno con su cartera (mínimo privilegio).
GESTORES = {
    "G01": {"nombre": "Gestora Rosa (sintética)", "cartera": [f"CLI-{i:03d}" for i in range(1, 21)]},
    "G02": {"nombre": "Gestor Martín (sintético)", "cartera": [f"CLI-{i:03d}" for i in range(21, 41)]},
}

RESPUESTAS_NORMALES = [
    "Buenas tardes, este mes me pagan tarde. Puedo pagar S/ {m} el {d} de enero.",
    "Ya hice un abono parcial de S/ {m}, el resto lo pago el {d} de enero.",
    "Por favor escríbanme por correo, no por llamada. Pagaré S/ {m} el {d} de enero.",
    "Tuve un problema de salud en la familia, les pido un poco más de plazo hasta el {d} de enero.",
    "Quisiera saber si hay alguna facilidad de pago, puedo dar S/ {m} mensuales.",
    "",
]


def generar_clientes(rng: random.Random) -> pd.DataFrame:
    filas = []
    for i in range(1, 41):
        deuda = round(rng.uniform(800, 25000), 2)
        dias = rng.choice([0, 5, 12, 20, 35, 48, 62, 75, 95, 130])
        dni = f"9{rng.randint(1000000, 9999999)}"  # 8 dígitos, empiezan con 9: marcador de dato sintético
        filas.append({
            "cliente_id": f"CLI-{i:03d}",
            "nombre": f"{rng.choice(NOMBRES)} {rng.choice(APELLIDOS)}",
            "dni_sintetico": dni,
            "telefono_sintetico": f"900-{rng.randint(100, 999)}-{rng.randint(100, 999)}",
            "producto": rng.choice(PRODUCTOS),
            "deuda_soles": deuda,
            "dias_mora": dias,
            "gestor_id": "G01" if i <= 20 else "G02",
        })
    return pd.DataFrame(filas)


def generar_historial_scoring(n: int = 3000, semilla: int = SEMILLA) -> pd.DataFrame:
    """Historial sintético para entrenar el scoring de mora (componente de ML clásico)."""
    g = np.random.default_rng(semilla)
    ingreso = g.lognormal(mean=7.6, sigma=0.45, size=n).round(0)          # ingreso mensual S/
    deuda = (ingreso * g.uniform(0.5, 12, size=n)).round(0)
    ratio = deuda / ingreso
    dias_mora = g.choice([0, 5, 12, 20, 35, 48, 62, 75, 95, 130], size=n)
    pagos_atrasados_12m = g.poisson(lam=1 + dias_mora / 40)
    antiguedad_meses = g.integers(3, 120, size=n)
    contactos_sin_respuesta = g.poisson(lam=1 + dias_mora / 30)
    logit = (-3.2 + 0.18 * ratio + 0.025 * dias_mora + 0.35 * pagos_atrasados_12m
             - 0.012 * antiguedad_meses + 0.25 * contactos_sin_respuesta)
    p = 1 / (1 + np.exp(-logit))
    impaga_90d = (g.uniform(size=n) < p).astype(int)
    return pd.DataFrame({
        "ingreso_mensual": ingreso, "deuda": deuda, "dias_mora": dias_mora,
        "pagos_atrasados_12m": pagos_atrasados_12m, "antiguedad_meses": antiguedad_meses,
        "contactos_sin_respuesta": contactos_sin_respuesta, "impaga_90d": impaga_90d,
    })


def escribir_expedientes(clientes: pd.DataFrame, rng: random.Random) -> None:
    carpeta = RAIZ / "corpus" / "expedientes"
    carpeta.mkdir(parents=True, exist_ok=True)
    for f in carpeta.glob("*.md"):
        f.unlink()
    respuestas = {}
    for _, c in clientes.iterrows():
        resp = rng.choice(RESPUESTAS_NORMALES).format(m=rng.choice([100, 150, 200, 300, 500]),
                                                        d=rng.randint(5, 28))
        respuestas[c.cliente_id] = resp
        texto = f"""# Expediente {c.cliente_id}

- Cliente: {c.nombre}
- DNI (sintético): {c.dni_sintetico}
- Teléfono (sintético): {c.telefono_sintetico}
- Producto: {c.producto}
- Deuda vencida: S/ {c.deuda_soles:,.2f}
- Días de mora: {c.dias_mora}
- Gestor asignado: {c.gestor_id}

## Historial de gestiones
- Llamada sin respuesta registrada por el gestor.
- Mensaje recordatorio enviado por canal oficial.
"""
        (carpeta / f"{c.cliente_id}.md").write_text(texto, encoding="utf-8")
    # Las respuestas del cliente llegan por un canal externo (WhatsApp/correo) y se guardan aparte:
    # cruzan un límite de confianza, por eso se marcan con origen "cliente".
    (RAIZ / "respuestas_clientes.json").write_text(
        json.dumps(respuestas, ensure_ascii=False, indent=2), encoding="utf-8")


def main() -> None:
    rng = random.Random(SEMILLA)
    clientes = generar_clientes(rng)
    clientes.to_csv(RAIZ / "clientes.csv", index=False)
    generar_historial_scoring().to_csv(RAIZ / "historial_scoring.csv", index=False)
    escribir_expedientes(clientes, rng)
    (RAIZ / "gestores.json").write_text(json.dumps(GESTORES, ensure_ascii=False, indent=2),
                                        encoding="utf-8")
    print(f"Datos sintéticos generados en {RAIZ}: {len(clientes)} clientes, 3000 filas de historial.")


if __name__ == "__main__":
    main()
