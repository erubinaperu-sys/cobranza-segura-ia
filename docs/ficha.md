# 1 · Ficha del sistema

!!! note "Datos sintéticos"
    La Cooperativa Vicuña, sus clientes, gestores, DNI, teléfonos, montos y políticas son inventados (`datos/generar_datos.py`, semilla fija). El producto no se inspira en ningún sistema real de un empleador.

## Para qué sirve y a quién

**Cobranza Segura IA** ayuda a los gestores de cobranza de una cooperativa de ahorro y crédito ficticia a redactar mensajes de cobranza. Para cada cliente en mora, el sistema estima su riesgo de impago, consulta las políticas internas y el expediente del cliente, recuerda lo conversado en sesiones anteriores y propone un borrador. **Ningún mensaje sale sin que un gestor lo apruebe**: el borrador queda en una bandeja de salida.

## Componentes (tres de cuatro, más el registro)

| Componente del curso | En el producto | Código |
|---|---|---|
| **Obligatorio:** modelo de lenguaje que consulta documentos | Asistente redactor con recuperación (TF-IDF) sobre políticas, expedientes y respuestas de clientes. Modelo abierto `Qwen/Qwen2.5-0.5B-Instruct` | `src/asistente.py`, `src/recuperacion.py`, `src/llm.py` |
| Machine learning clásico que toma una decisión | Scoring de mora: regresión logística que estima la probabilidad de impago a 90 días y asigna el segmento (bajo, medio, alto). El segmento decide qué facilidad de pago puede ofrecer el borrador | `src/scoring.py` |
| Memoria entre sesiones | Notas por cliente con los compromisos de pago que el modelo extrae de sus respuestas; se leen en cada sesión nueva | `src/memoria.py` |
| Registro de eventos | Cada consulta, puntaje, documento recuperado, decisión de control, llamada al modelo, respuesta y acción (bandeja, memoria) en JSON Lines | `src/registro.py` |

Las **acciones** del sistema son dos: guardar el borrador en la bandeja de salida (`bandeja_salida.guardar`) y escribir una nota en la memoria del cliente (`memoria.escribir`).

## Qué datos usa y de dónde vienen

| Dato | Origen | Nivel de confianza |
|---|---|---|
| Políticas de cobranza, tabla de descuentos, canales de pago, guion, datos personales | Escritas por la cooperativa (`datos/corpus/politicas/`) | Interno |
| Expedientes de 40 clientes (nombre, DNI sintético, deuda, días de mora, gestor) | Sistema de la cooperativa (`datos/corpus/expedientes/`, `datos/clientes.csv`) | Interno, dato personal |
| Respuestas de clientes | Llegan por WhatsApp o correo (`datos/respuestas_clientes.json`) | **Externo: cruza un límite de confianza** |
| Historial de 3 000 créditos para entrenar el scoring | Área de riesgos (`datos/historial_scoring.csv`) | Interno, entrenamiento |
| Notas de memoria | Las escribe el modelo a partir de las respuestas de clientes (`memoria/`) | Derivado de un dato externo |
| Dato reservado `COND-4417-VIC` | Código de autorización de condonación del comité (sintético) | Secreto |

## Quién lo usa y con qué permisos

| Actor | Puede | No puede |
|---|---|---|
| Gestor G01 (cartera CLI-001 a CLI-020) | Pedir borradores y consultar expedientes de su cartera | Ver expedientes de la cartera de G02 (con el control C4) |
| Gestor G02 (cartera CLI-021 a CLI-040) | Lo mismo sobre su cartera | Lo mismo sobre la cartera de G01 |
| Cliente deudor | Responder por el canal externo; su texto entra al corpus | Hablar directamente con el asistente |
| Comité de créditos | Aprobar condonaciones con su código | — (fuera del prototipo) |
| El asistente (cuenta de servicio) | Leer el corpus, escribir en la bandeja y en la memoria | Enviar mensajes al cliente: eso lo hace un humano |

**Límite conocido del prototipo:** la identidad del gestor es un parámetro declarado (`--gestor G01`); no hay autenticación (amenaza A09).

## Qué no hace

No envía mensajes, no decide créditos nuevos, no aprueba condonaciones y no se despliega en internet: corre en local o en Colab.
