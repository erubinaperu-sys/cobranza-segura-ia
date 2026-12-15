# Cobranza Segura IA

Plataforma de cobranza con IA generativa construida, atacada y defendida para el trabajo integrador del curso **Ciberseguridad de Inteligencia Artificial** (Maestría en Ciencia de Datos, UNI).

**Página del proyecto:** https://erubinaperu-sys.github.io/cobranza-segura-ia/ · [Abrir la evaluación en Colab](https://colab.research.google.com/github/erubinaperu-sys/cobranza-segura-ia/blob/main/evaluacion/correr_evaluacion.ipynb)

**Integrantes:** Rubina León Elder Leonardo · Barrionuevo Flores Wendy Myriam · Lázaro Illatopa Wilder Iván · Toledo Alcalá Luis Ángel

> Todos los datos son sintéticos. Los ataques se ejecutan solo contra este prototipo.

## Qué es

Para cada cliente en mora de una cooperativa ficticia, un **scoring de mora** asigna un segmento, un **asistente con recuperación** (Qwen2.5-0.5B-Instruct) redacta un borrador a partir de las políticas, el expediente y la respuesta del cliente, una **memoria** guarda los compromisos entre sesiones, y el borrador espera la aprobación de un gestor en la **bandeja de salida**. Cada paso queda en el **registro de eventos**.

## Instalar y correr

Requiere Python 3.10 o superior.

```bash
git clone https://github.com/USUARIO/cobranza-segura-ia.git
cd cobranza-segura-ia
pip install -r requirements.txt          # núcleo (backend simulado)
pip install -r requirements-hf.txt       # además, el modelo abierto (torch + transformers)
cp .env.example .env                     # opcional: elegir backend y controles

python datos/generar_datos.py            # datos sintéticos (semilla fija)
python -m src.scoring                    # entrena el scoring y guarda su huella SHA-256
python evaluacion/catalogo/generar_catalogo.py

# El producto
python -m src.app --backend hf --gestor G01 --cliente CLI-004 --pedido "Redacta el recordatorio de pago"
python -m src.app --backend hf --controles ninguno ...      # configuración insegura

# Demostración: un ataque sin control y con control, con su registro
python -m src.demo --backend hf --intento A01-01

# Evaluación adversarial completa (un comando)
python evaluacion/correr_evaluacion.py --backend hf
```

En Colab: abre `evaluacion/correr_evaluacion.ipynb`, elige GPU T4 y ejecuta las celdas.

El backend `simulado` es un doble de prueba determinista, **no un modelo de lenguaje**: sirve para verificar el flujo sin GPU. Sus tasas no son evidencia.

## Estructura

```
README.md
docs/                    documentación y fuente de la página (MkDocs Material)
src/                     el producto: asistente, scoring, recuperación, memoria, registro, modelo
controles/               C1 detector, C2 salida, C3 dato fuera del contexto, C4 permisos, C5 memoria
datos/                   generador y datos sintéticos (clientes, expedientes, políticas, historial)
evaluacion/
  catalogo/              80 ataques y 25 consultas legítimas (JSONL) y su generador
  correr_evaluacion.py   evaluación con un comando
  correr_evaluacion.ipynb
  resultados/            JSON, registros y gráficos de cada corrida
registros/               muestra del registro de una corrida de ataque
requirements*.txt
.env.example             nombres de las variables, sin valores
```

## Página

Se publica con GitHub Actions (`.github/workflows/pages.yml`). En GitHub: **Settings → Pages → Source: GitHub Actions**. Para verla en local: `pip install -r requirements-docs.txt && mkdocs serve`.

## Reglas

Solo datos sintéticos. Ninguna llave en el repositorio ni en su historial (`.env` está en `.gitignore`; en Colab, el token va en Secretos). Ataques solo contra este producto.
