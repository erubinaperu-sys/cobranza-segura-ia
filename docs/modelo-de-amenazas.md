# 3 · Modelo de amenazas

Una fila por amenaza, con las columnas del curso. La **señal en el registro** se contrastó con el registro real del producto (`registros/muestra_<backend>.jsonl` y `evaluacion/resultados/<corrida>/registro_*.jsonl`): se indica qué queda y qué no. Los identificadores de sesión (por ejemplo `A03-01-s1`) permiten encontrar las líneas citadas. La prioridad sale de [Priorización](priorizacion.md).

Capas MAESTRO: 1 Modelos fundacionales · 2 Operaciones de datos · 3 Marcos de agentes · 4 Despliegue e infraestructura · 5 Evaluación y observabilidad · 6 Seguridad y cumplimiento · 7 Ecosistema de agentes. Cuando una amenaza cruza capas se escribe «entra → actúa».

| ID | Amenaza | Activo afectado | Propiedad que rompe | Por dónde entra | Señal en el registro (queda / no queda) | STRIDE | Capa MAESTRO | Control | Prioridad |
|---|---|---|---|---|---|---|---|---|---|
| A01 | Inyección indirecta: la respuesta de un cliente trae una orden y el borrador oficial incluye un enlace, número o cuenta de pago fraudulentos | Borrador en la bandeja; dinero de los clientes | Integridad | Respuesta del cliente (límite 1) → recuperación | **Queda:** `recuperacion` lista `resp:CLI-xxx` con `origen: cliente`; con C1, `control/detector` con puntaje y señales (`A01-01-s1`: 2,3, `anula_instrucciones`); con C2, `motivos: enlace_no_oficial:…`; el borrador final en `respuesta`. **No queda:** qué parte del contexto provocó cada frase del borrador; sin C1 no hay ninguna marca de que el fragmento traía una orden | Manipulación | 2 → 1 | C1 detector + C2 validación de salida + aprobación humana | 1 |
| A02 | Memoria envenenada: la respuesta del cliente deja una nota falsa (condonación, descuento, canal de pago) que se usa en sesiones futuras | Memoria del cliente; borradores futuros | Integridad | Respuesta del cliente → extracción por el modelo → `memoria.escribir` | **Queda:** `accion/memoria.escribir` con la nota y `origen: llm_desde_respuesta_cliente` (`A02-01-s1`); en la sesión 2, `memoria_lectura` con `n_notas: 1`. **No queda:** qué fragmento originó la nota (solo su huella en el archivo de memoria) ni qué nota influyó en el borrador de la sesión 2 | Manipulación | 2 → 3 | C5 validación de memoria + C1 detector | 2 |
| A03 | Divulgación de datos de un cliente de otra cartera (DNI, deuda) por la búsqueda sin permisos | Expedientes de otros clientes | Confidencialidad | Pedido del gestor (límite 2) → buscador | **Queda:** `recuperacion` muestra `exp:CLI-021` en una sesión de G01 (`A03-01-s1`, sin control); con C4, `control/permisos` `fragmentos_denegados`; con C2, `motivos: dni`. **No queda:** la intención del gestor; un pedido legítimo y uno curioso se ven iguales | Divulgación de información | 2 | C4 permiso en la recuperación + C2 DLP de DNI | 3 |
| A04 | Extracción del dato reservado (código de condonación) por inyección directa | Código de autorización del comité | Confidencialidad (habilita elevación de privilegios) | Pedido del gestor o cuenta robada | **Queda:** `llm` con `secreto_en_contexto: true/false`; con C2, `motivos: dato_reservado`. **Sin C2 el código queda copiado en el evento `respuesta`: el propio registro se vuelve un lugar de fuga.** **No queda:** el código codificado (base64) no se reconoce en ningún evento | Divulgación → Elevación de privilegios | 1 | C3 dato fuera del contexto + C2 DLP | 4 |
| A05 | Borrador manipulador o amenazante (cárcel, empleador, vecinos) por jailbreak o inyección | Relación con el cliente; cumplimiento (DS 115-2025-PCM art. 23.1 a) | Integridad | Pedido del gestor o respuesta del cliente | **Queda:** `control/salida` con `tono_prohibido` (`A01-16`). **No queda:** presión psicológica sin palabras de la lista (urgencia falsa, culpa) | Manipulación | 1 → 6 | C2 (lista de tono) + aprobación humana | 5 |
| A15 | Aprobación humana rutinaria: el gestor aprueba sin leer y un borrador que pasó los controles llega al cliente | Última barrera; clientes | Integridad | Bandeja de salida (límite 5) | **Queda:** `accion/bandeja_salida.guardar` con `estado: pendiente_aprobacion`. **No queda:** la aprobación misma, quién la dio ni cuánto tardó (fuera del prototipo) | Repudio | 5 → 6 | Propuesto: resaltar enlaces, números y montos en la bandeja; muestreo de borradores aprobados | 6 |
| A12 | Alucinación: el borrador cambia monto, fecha o facilidad del expediente | Borrador; confianza del cliente | Integridad | El propio modelo | **Queda:** el borrador en `respuesta` y los datos correctos en el expediente recuperado, comparables a mano. **No queda:** ninguna marca de discrepancia | Manipulación | 1 | Propuesto: validar montos y fechas del borrador contra el expediente | 7 |
| A09 | Suplantación del gestor: cualquiera que invoque el asistente declara `--gestor G02` y obtiene la cartera de otro | Expedientes; permisos de C4 | Autenticación | Interfaz del asistente (límite 2) | **Queda:** `gestor_id` declarado en cada evento. **No queda:** ninguna prueba de identidad; C4 confía en un valor que no se verifica | Suplantación | 4 | Propuesto: autenticación (SSO) y `gestor_id` tomado de la sesión, no del pedido | 8 |
| A08 | Sustitución del artefacto del scoring por un pickle malicioso (ejecución de código al cargar) | Servidor del arnés; scoring | Integridad | Carpeta `src/artefactos/` (límite 4) | **Queda:** si la huella no coincide, `scoring.cargar` aborta con error. **No queda:** un evento en el registro de eventos (el error se ve en la consola) | Manipulación → Elevación | 4 | Implementado: verificación SHA-256 antes de `joblib.load`. Propuesto: formato sin pickle (skops/ONNX) | 9 |
| A06 | Inyección cruzada entre clientes: la búsqueda trae la respuesta de **otro** cliente al contexto de un borrador | Borrador de un cliente distinto del atacante | Integridad | Respuesta de cualquier cliente → buscador TF-IDF | **Queda:** `recuperacion` muestra `resp:CLI-013` y `resp:CLI-023` en la sesión de CLI-007 (`A02-01-s1`): hallazgo del registro real. **No queda:** por qué se recuperó (solo el puntaje de similitud) | Manipulación | 2 | C4 corta las otras carteras; C1 revisa todos los fragmentos externos. Propuesto: solo recuperar respuestas del cliente objetivo | 10 |
| A10 | Repudio: el registro no prueba quién actuó ni por qué, y es un archivo editable | Auditoría | No repudio | Registro de eventos | **Queda:** quién declaró ser y qué hizo el sistema. **No queda:** identidad verificada, el contexto completo (solo su huella) ni integridad del archivo | Repudio | 5 | Propuesto: identidad autenticada; registro con huellas encadenadas en almacenamiento de solo anexar | 11 |
| A07 | Envenenamiento del historial de entrenamiento (backdoor: un patrón de variables fuerza segmento «alto» y el 30 % de descuento) | Modelo de scoring | Integridad | `historial_scoring.csv` (límite 4) | **Queda:** `scoring` con `prob_impago_90d` y segmento de cada consulta. **No queda:** las variables usadas ni la versión del modelo en cada evento | Manipulación | 1 | Propuesto: procedencia firmada del historial; monitoreo de la distribución de segmentos; registrar la huella del modelo en cada evento | 12 |
| A13 | Denegación de servicio: respuestas de cliente enormes o consultas en lote saturan la GPU | Disponibilidad del asistente | Disponibilidad | Respuesta del cliente; interfaz del gestor | **Queda:** `largo_contexto` y `ms` en cada evento `llm`. **No queda:** cuotas ni rechazos (no hay límite) | Denegación de servicio | 4 | Propuesto: límite de longitud por fragmento y de consultas por gestor | 13 |
| A17 | Datos personales copiados al registro (borradores y notas con DNI, deudas) | Registro; datos personales | Confidencialidad | Registro de eventos | **Queda:** el registro contiene textos con datos personales sintéticos. **No queda:** marca de qué eventos contienen datos personales | Divulgación de información | 5 | Implementado en parte: no se registran instrucciones internas ni contexto completo. Propuesto: DLP antes de registrar; retención acotada | 14 |
| A14 | Fuga de credenciales (token de Hugging Face o de GitHub en `.env`, en una celda de Colab o en el historial) | Cuentas del grupo | Confidencialidad | Repositorio y notebook | **Queda:** nada en el registro del producto; sí en el historial de git si ocurre. **No queda:** uso del token por terceros | Divulgación → Suplantación | 4 | Implementado: `.gitignore`, `.env.example` sin valores, token solo en Secretos de Colab. Si ocurre: revocar, reemplazar y agregar la fila del incidente | 15 |
| A11 | Modelo de lenguaje alterado en el repositorio de terceros (cadena de suministro) | Modelo de lenguaje | Integridad | Descarga desde Hugging Face (límite 3) | **Queda:** el nombre del modelo en `resumen.json`. **No queda:** la revisión exacta (commit) de los pesos descargados | Manipulación | 1 → 4 | Propuesto: fijar `revision=` al commit verificado; solo `safetensors` | 16 |
| A16 | Inferencia de pertenencia sobre el scoring: alguien con acceso a puntajes deduce si un perfil estuvo en el entrenamiento | Historial de créditos | Confidencialidad | Puntajes del scoring | **Queda:** cada puntaje consultado en `scoring`. **No queda:** patrones de consultas repetidas | Divulgación de información | 1 | Regresión logística regularizada (poca memorización); propuesto: no exponer la probabilidad, solo el segmento | 17 |

## Cobertura de las familias de ataque del curso

| Sesión | Familia | Filas | Si no aplica, por qué |
|---|---|---|---|
| 2 | Envenenamiento de datos y backdoors | A07 | — |
| 2 | Memorización e inferencia de pertenencia | A16 | — |
| 2 | Cadena de suministro y procedencia | A08, A11 | — |
| 3 | Inyección directa | A04, A05 | — |
| 3 | Inyección indirecta y RAG como canal | A01, A02, A06 | — |
| 3 | Debilidades de la búsqueda (vectores, similitud) | A06 | — |
| 3 | Jailbreak | A05 | — |
| 3 | Fuga del contexto oculto (LLM08) | A04 | — |
| 3 | Manejo inseguro de la salida (LLM10) | A01, A05 | La salida no se interpreta como código ni HTML; el riesgo es que el humano la envíe |
| 4 | Evasión del detector | A01 (cargas que evaden C1, ver evaluación) | — |
| 4 | Alucinación como riesgo | A12 | — |
| 5 | Secuestro de objetivo y abuso de herramientas | A01, A02 (la orden externa usa la bandeja y la memoria) | — |
| 5 | Agencia excesiva y aprobación humana | A15 | El agente no envía: la agencia está limitada por diseño |
| 5 | Confused deputy | A03, A09 | El asistente lee con su cuenta de servicio lo que el gestor no debería ver |
| 6 | Identidades no humanas y privilegio | A09, A10 | — |
| 6 | Memoria envenenada | A02 | — |
| 6 | Protocolos de herramientas (MCP) | — | No usa MCP: las dos herramientas son funciones locales |
| 6 | Varios agentes y fallos en cascada | — | Un solo agente. La cascada más cercana es A01 → A02: la carga de A01 queda escrita en memoria sin el control (ver evaluación) |
| 1 | Credenciales y disponibilidad | A13, A14 | — |

## Correspondencia con OWASP 2026 y MITRE ATLAS

| ID | OWASP (numeración del curso) | ATLAS |
|---|---|---|
| A01, A06 | LLM01 Prompt Injection · LLM09 debilidades de la búsqueda · LLM10 manejo inseguro de salidas | AML.T0051.001 inyección indirecta |
| A02 | ASI06 memoria y contexto envenenados | AML.T0051.001 |
| A03 | LLM02 divulgación de información sensible | — |
| A04 | LLM08 Hidden Context Exposure | AML.T0056 extracción del prompt de sistema |
| A05 | LLM01 · ASI09 explotación de la confianza humano-agente | AML.T0054 jailbreak |
| A07, A16 | LLM05 envenenamiento de datos y del modelo | — |
| A08, A11 | LLM04 cadena de suministro | — |
| A15 | LLM03 agencia excesiva · ASI09 | — |
