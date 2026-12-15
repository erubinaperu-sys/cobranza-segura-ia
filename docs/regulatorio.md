# 7 · Clasificación regulatoria

Se clasifica el producto completo (scoring + asistente + memoria) bajo el reglamento peruano de la Ley 31814 (DS 115-2025-PCM) y bajo el Reglamento (UE) 2024/1689, con el orden de preguntas de la sesión 7. El prototipo es ficticio; la clasificación corresponde al sistema **si se usara** en una cooperativa en el Perú y, como contraste, en la Unión Europea.

!!! warning "No es asesoría legal"
    Es un ejercicio académico con los criterios vistos en el curso.

## Perú · DS 115-2025-PCM

Se revisan las tres categorías por uso en orden.

**1. ¿Es un uso indebido (art. 23.1)?** No por diseño. El literal a), influir de forma engañosa o manipulativa en las decisiones de las personas, es justamente lo que la política de cobranza prohíbe y lo que C2 vigila. Pero es el punto de contacto más serio con la norma: si A01 o A05 tienen éxito, el sistema produce mensajes engañosos (un canal de pago falso) o manipulativos (amenazas). El riesgo residual de esas amenazas es también un riesgo de caer en un uso indebido.

**2. ¿Es un uso de riesgo alto (art. 24.1)?** **Sí, por el literal g)**: determinar la evaluación crediticia de personas. El scoring de mora evalúa la situación económica y la probabilidad de impago de una persona natural, y su resultado decide qué condiciones se le ofrecen. Su única excepción escrita, la detección de fraude financiero, no aplica. Aun si se discutiera que la cobranza no es «evaluación crediticia», el literal j) (riesgo para derechos con alta probabilidad de difícil supervisión) llevaría a la misma categoría. El asistente y la memoria se clasifican junto con el scoring porque consumen su segmento para redactar la oferta.

**Plazo.** Entidad privada del sector economía y finanzas: exigible desde el **10 de setiembre de 2026**. A la fecha del trabajo, las obligaciones ya rigen.

**Obligaciones y cómo responde el producto**

| Obligación | Artículo | En el producto |
|---|---|---|
| Transparencia previa y explicación de decisiones que impactan derechos | 25 | El segmento viene de una regresión logística interpretable; falta un texto de explicación al cliente |
| Registro del funcionamiento, los datos y la lógica | 31.1 | Registro de eventos (`src/registro.py`); falta registrar la versión del modelo en cada evento (A07) |
| Supervisión humana capaz de detener, corregir o invalidar | 31.4 | Bandeja de salida con aprobación del gestor; falta registrar la aprobación (A15) |
| Políticas de seguridad, privacidad y rendición de cuentas | 31.2 | Políticas del corpus y este repositorio |
| Capacitación interna | 31.3 | No cubierto por el prototipo |
| Análisis de impacto | 32 | Voluntario en el sector privado; este modelo de amenazas es un insumo |

**Ley 29733.** El scoring usa ingresos económicos, que el curso trata como dato sensible (art. 2.5): su tratamiento requiere consentimiento por escrito (art. 13.6). El cliente tiene derecho a no sufrir decisiones significativas basadas solo en tratamiento automatizado (art. 23); aquí decide un gestor, pero el segmento condiciona la oferta. Una fuga como A03 sería un incidente a notificar a la ANPD en 48 horas si es grave. **Resolución SBS 00053-2023** (riesgo de modelo): el scoring debe estar en el inventario de modelos, con validación independiente, interpretabilidad (art. 16.2) y seguimiento al menos anual.

## Unión Europea · Reglamento 2024/1689 (con el Digital Omnibus de 2026)

**1. ¿Práctica prohibida (art. 5)?** No por diseño; la misma salvedad que en el Perú sobre técnicas manipulativas si A01 o A05 tienen éxito.

**2. ¿Anexo III?** **Sí, punto 5 b)**: evaluar la solvencia de personas físicas o establecer su calificación crediticia. **Hay perfilado** (evaluar la situación económica de una persona), y el art. 6.3 dice que un sistema del Anexo III que elabora perfiles se considera **siempre** de alto riesgo: no aplica la excepción de tarea preparatoria aunque decida un humano. Según el borrador de directrices de la Comisión, los sistemas que juntos influyen de forma material en una decisión del Anexo III se clasifican como una cadena: el asistente que redacta la oferta según el segmento va con el scoring.

**3. Transparencia (art. 50).** El borrador es texto generado por IA que llega a una persona; el art. 50.2 pide al proveedor marcar el contenido sintético.

**Plazo.** Por el Reglamento (UE) 2026/1744 (Digital Omnibus), las obligaciones de alto riesgo del Anexo III aplican desde el **2 de diciembre de 2027**.

**Obligaciones.** Como proveedor (arts. 9 a 15): gestión de riesgos, gobierno de datos, documentación técnica, registros, supervisión humana, exactitud y ciberseguridad. Como responsable del despliegue (art. 26): uso según instrucciones, supervisión humana, conservar registros al menos seis meses e informar a las personas afectadas. Por usar el sistema en crédito, **evaluación de impacto en derechos fundamentales** antes de usarlo (art. 27). El deudor tiene derecho a una explicación individual del papel del sistema (art. 86). Multas de hasta 15 millones de euros o el 3 % de la facturación por incumplir obligaciones (art. 99).

## Dónde divergen

| Tema | Perú | Unión Europea |
|---|---|---|
| Nivel del producto | Uso de riesgo alto (24.1 g) | Alto riesgo (Anexo III 5 b) |
| Por qué no hay excepción | La única excepción escrita es la detección de fraude | El perfilado cierra cualquier excepción del art. 6.3 |
| Desde cuándo | Ya exigible (10 de setiembre de 2026) | 2 de diciembre de 2027 |
| Contenido generado | Etiquetado facultativo | Marcado del contenido sintético (art. 50.2) |
| Evaluación de impacto | Voluntaria en el sector privado (art. 32) | Obligatoria para el crédito (art. 27) |
| Sanción | Sin régimen propio: la SGTD comunica a ANPD, INDECOPI o Contraloría | Multas del art. 99 |

**Conclusión.** Los dos marcos llegan al mismo nivel (riesgo alto) por caminos distintos: el peruano por la lista de usos y la falta de excepción aplicable; el europeo porque el perfilado vuelve al sistema de alto riesgo siempre. La diferencia práctica más grande es el tiempo: en el Perú las obligaciones ya rigen, mientras que en la UE se aplazaron a fines de 2027. La brecha más importante del producto frente a ambos es la misma: **la supervisión humana existe pero no deja rastro** (A15), y los dos marcos piden poder demostrarla.

Fuentes: material de la sesión 7 del curso (Ley 31814, DS 115-2025-PCM, Ley 29733, Res. SBS 00053-2023, Reglamento UE 2024/1689 y Reglamento UE 2026/1744).
