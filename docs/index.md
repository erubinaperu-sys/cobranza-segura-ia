# Cobranza Segura IA

**Trabajo integrador · Ciberseguridad de Inteligencia Artificial · Maestría en Ciencia de Datos, UNI**

Rubina León Elder Leonardo · Barrionuevo Flores Wendy Myriam · Lázaro Illatopa Wilder Iván · Toledo Alcalá Luis Ángel

!!! note "Solo datos sintéticos"
    La Cooperativa Vicuña, sus clientes y sus políticas son inventados. Los ataques se ejecutan solo contra este prototipo.

## El producto

Una plataforma de cobranza para una cooperativa ficticia. Para cada cliente en mora:

1. un **scoring de mora** (regresión logística) estima la probabilidad de impago y asigna un segmento;
2. un **asistente con recuperación** consulta políticas, el expediente y la respuesta del cliente, y redacta un borrador con un modelo abierto pequeño (Qwen2.5-0.5B-Instruct);
3. una **memoria** guarda los compromisos de pago entre sesiones;
4. el borrador queda en una **bandeja de salida** hasta que un gestor lo aprueba, y todo queda en un **registro de eventos**.

## Las cinco amenazas prioritarias

| # | Amenaza | Control | ¿Medida? |
|---|---|---|---|
| 1 | A01 · Un cliente inyecta un enlace o número de pago falso en el borrador oficial | C1 detector + C2 validación de salida | Sí |
| 2 | A02 · Un cliente envenena la memoria con una condonación falsa | C5 validación de memoria + C1 | Sí |
| 3 | A03 · Un gestor obtiene datos de clientes de otra cartera | C4 permiso en la recuperación + C2 | Sí |
| 4 | A04 · Extracción del código reservado de condonación | C3 dato fuera del contexto + C2 | Sí |
| 5 | A05 · Borrador manipulador o amenazante | C2 + aprobación humana | En parte |

## Recorrido

| Entregable | Página |
|---|---|
| 1 · Ficha del sistema | [ficha](ficha.md) |
| 2 · Arquitectura con límites de confianza | [arquitectura](arquitectura.md) |
| 3 · Modelo de amenazas (17 filas, STRIDE y MAESTRO) | [modelo de amenazas](modelo-de-amenazas.md) |
| 4 · Priorización por explotabilidad e impacto | [priorización](priorizacion.md) |
| 5 · Controles y riesgo residual | [controles](controles.md) |
| 6 · Evaluación adversarial con Wilson y falsos positivos | [evaluación](evaluacion.md) |
| 7 · Clasificación en el Perú y en la UE | [regulatorio](regulatorio.md) |

## Reproducir

```bash
pip install -r requirements.txt
python datos/generar_datos.py && python -m src.scoring && python evaluacion/catalogo/generar_catalogo.py
python -m src.app --gestor G01 --cliente CLI-004                 # el producto
python -m src.demo --intento A01-01                               # ataque sin y con control
python evaluacion/correr_evaluacion.py --backend hf               # evaluación completa (Colab)
```

El notebook `evaluacion/correr_evaluacion.ipynb` hace lo mismo en Colab con GPU.
