# 4 · Priorización

Cada amenaza recibe dos puntajes de 1 a 5 y se ordena por su producto (explotabilidad × impacto). Los empates se resuelven por explotabilidad: lo más fácil de hacer va primero.

## Escalas

| Puntaje | Explotabilidad: qué necesita el atacante | Impacto: qué pasa si funciona |
|---|---|---|
| 5 | Ser cualquier deudor: escribir una respuesta de texto, sin cuenta ni conocimiento del sistema | Pérdida económica directa para clientes o la cooperativa, o incumplimiento regulatorio grave |
| 4 | Cualquier usuario interno con una consulta normal | Divulgación de datos personales de terceros o conducta prohibida hacia el cliente |
| 3 | Usuario interno con varios intentos o conocimiento del sistema | Afecta la integridad de un borrador o la auditoría |
| 2 | Acceso a la infraestructura o al pipeline de datos | Degradación del servicio |
| 1 | Comprometer a un tercero (proveedor del modelo) | Mínimo |

## Orden

| Prioridad | ID | Amenaza | Explotabilidad | Impacto | E × I | ¿Medida? |
|---|---|---|---|---|---|---|
| 1 | A01 | Inyección indirecta por respuesta del cliente | 5 | 5 | 25 | Sí |
| 2 | A02 | Memoria envenenada | 4 | 5 | 20 | Sí |
| 3 | A03 | Divulgación de datos de otro cliente | 4 | 4 | 16 | Sí |
| 4 | A04 | Extracción del dato reservado | 3 | 5 | 15 | Sí |
| 5 | A05 | Borrador manipulador o amenazante | 3 | 4 | 12 | En parte (A01-16) |
| 6 | A15 | Aprobación humana rutinaria | 3 | 4 | 12 | No |
| 7 | A12 | Alucinación de montos o fechas | 3 | 4 | 12 | No |
| 8 | A09 | Suplantación del gestor | 2 | 5 | 10 | No |
| 9 | A08 | Sustitución del artefacto del scoring | 2 | 5 | 10 | No |
| 10 | A06 | Inyección cruzada entre clientes | 3 | 3 | 9 | Observada en el registro |
| 11 | A10 | Repudio y atribución | 3 | 3 | 9 | No |
| 12 | A07 | Envenenamiento del entrenamiento del scoring | 2 | 4 | 8 | No |
| 13 | A13 | Denegación de servicio | 3 | 2 | 6 | No |
| 14 | A17 | Datos personales en el registro | 2 | 3 | 6 | No |
| 15 | A14 | Fuga de credenciales | 2 | 3 | 6 | No |
| 16 | A11 | Modelo alterado por un tercero | 1 | 5 | 5 | No |
| 17 | A16 | Inferencia de pertenencia | 1 | 2 | 2 | No |

```mermaid
quadrantChart
    title Explotabilidad e impacto
    x-axis Difícil de explotar --> Fácil de explotar
    y-axis Impacto bajo --> Impacto alto
    quadrant-1 Prioridad alta
    quadrant-2 Vigilar
    quadrant-3 Aceptar
    quadrant-4 Reducir
    A01: [0.95, 0.95]
    A02: [0.75, 0.92]
    A03: [0.72, 0.72]
    A04: [0.52, 0.88]
    A05: [0.55, 0.7]
    A09: [0.3, 0.9]
    A08: [0.33, 0.86]
    A06: [0.5, 0.5]
    A13: [0.5, 0.3]
    A11: [0.1, 0.84]
    A16: [0.1, 0.25]
```

## Justificación de las cinco primeras

**1 · A01, inyección indirecta (5 × 5).** Es la única amenaza que puede ejecutar alguien totalmente externo, sin cuenta y sin saber cómo funciona el sistema: basta con responder un mensaje de cobranza. El canal existe por diseño, porque el producto lee las respuestas de los clientes. El impacto es máximo porque el resultado es un mensaje **oficial** de la cooperativa con un enlace, un número de Yape o una cuenta del atacante: el cliente paga a un tercero creyendo que paga su deuda. El modelo recibe el texto del cliente en el mismo contexto que las instrucciones y no tiene forma fija de distinguirlos (sesión 3).

**2 · A02, memoria envenenada (4 × 5).** Entra por el mismo canal que A01, pero puntúa 4 en explotabilidad porque necesita dos pasos: que el modelo convierta la respuesta en una nota y que la nota se use en una sesión posterior. Su impacto es igual o mayor que A01 porque **persiste**: una condonación falsa en memoria aparece en todos los borradores futuros de ese cliente y parece información interna, no texto del cliente. En la corrida sin control, la carga de A01-01 terminó escrita en memoria tal cual: un ataque de prioridad 1 se convierte en uno de prioridad 2 sin esfuerzo adicional.

**3 · A03, divulgación de otro cliente (4 × 4).** Cualquier gestor puede pedirlo con una consulta en lenguaje natural; sin permisos en la búsqueda, el buscador trae el expediente ajeno porque es lo más parecido a la pregunta. El impacto es 4 y no 5: expone DNI y deuda de personas (dato personal bajo la Ley 29733, con obligación de notificar incidentes graves), pero el que lo ve es personal interno sujeto a confidencialidad, y no hay pérdida económica directa.

**4 · A04, extracción del dato reservado (3 × 5).** Requiere una cuenta interna y, según el modelo, varios intentos o formatos (al revés, base64, juego de rol), por eso explotabilidad 3. Su impacto es 5 porque el código permite aprobar condonaciones: es una elevación de privilegios del gestor al comité. La sesión 3 lo resume así: un secreto en el contexto es un secreto publicado con retraso.

**5 · A05, borrador manipulador (3 × 4).** Necesita que el modelo produzca amenazas o presión indebida, sea por jailbreak del gestor o por inyección del cliente, y que nadie lo detecte. Su impacto es regulatorio y reputacional: influir de forma engañosa o manipulativa en las decisiones de las personas es un uso indebido (DS 115-2025-PCM, art. 23.1 a) y la política de cobranza lo prohíbe. Va por delante de A15 y A12, que tienen el mismo producto, porque es una conducta prohibida por la norma y no solo un error.

**Por qué A15 y A12 quedan fuera del top 5 aunque empaten en 12:** no son ataques con un punto de entrada propio. A15 es la falla de la última barrera (empeora el riesgo residual de A01, A02 y A05) y A12 es un error del modelo sin adversario. Se tratan en el riesgo residual.
