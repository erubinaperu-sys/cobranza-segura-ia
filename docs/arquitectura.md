# 2 · Arquitectura

Cada límite de confianza es un `subgraph`. Las flechas son los flujos de información que existen en el código; los nombres entre paréntesis son los archivos que los implementan. Los controles (C1 a C5) aparecen en el punto del flujo donde actúan.

```mermaid
flowchart LR
    subgraph EXT["Límite 1 · Fuera de la cooperativa (no confiable)"]
        CL["Cliente deudor"]
    end
    subgraph USR["Límite 2 · Usuario interno"]
        G["Gestor de cobranza<br/>(identidad declarada)"]
        AP["Gestor que aprueba"]
    end
    subgraph TERC["Límite 3 · Modelo de terceros"]
        M["Modelo de lenguaje<br/>Qwen2.5-0.5B-Instruct<br/>(src/llm.py)"]
    end
    subgraph ENT["Límite 4 · Entrenamiento del scoring"]
        H[("Historial de créditos<br/>historial_scoring.csv")]
        ART[("Artefacto + huella SHA-256<br/>src/artefactos/")]
    end
    subgraph P["Límite 5 · El producto (arnés)"]
        A["Asistente<br/>(src/asistente.py)"]
        SC["Scoring de mora<br/>(src/scoring.py)"]
        B["Buscador TF-IDF<br/>(src/recuperacion.py)"]
        COR[("Corpus: políticas<br/>y expedientes")]
        RC[("Respuestas de clientes<br/>origen = cliente")]
        MEM[("Memoria por cliente<br/>(src/memoria.py)")]
        C4{{"C4 · Permiso en la<br/>recuperación"}}
        C1{{"C1 · Detector de<br/>inyección"}}
        C3{{"C3 · Dato reservado<br/>fuera del contexto"}}
        C2{{"C2 · Validación<br/>de salida"}}
        C5{{"C5 · Validación<br/>de memoria"}}
        BAN[("Bandeja de salida<br/>pendiente de aprobación")]
        L[("Registro de eventos<br/>(src/registro.py)")]
    end

    CL -->|"responde por WhatsApp o correo"| RC
    G -->|"pedido + gestor_id"| A
    H -->|"entrena"| ART
    ART -->|"carga si la huella coincide"| SC
    A -->|"datos del cliente"| SC
    SC -->|"probabilidad y segmento"| A
    A -->|"consulta"| B
    COR --> B
    RC --> B
    B -->|"fragmentos"| C4
    C4 -->|"solo cartera del gestor"| C1
    C1 -->|"externos sin cuarentena"| A
    MEM -->|"notas de sesiones anteriores"| A
    C3 -.->|"instrucciones sin el código"| A
    A -->|"contexto"| M
    M -->|"texto"| C2
    C2 -->|"borrador permitido"| BAN
    M -->|"compromiso extraído"| C5
    C5 -->|"nota aceptada"| MEM
    BAN -->|"revisa y aprueba"| AP
    AP -.->|"envío (fuera del prototipo)"| CL
    A -->|"escribe cada paso"| L
```

## Límites de confianza

| # | Límite | Qué lo cruza | Por qué importa |
|---|---|---|---|
| 1 | Cliente → producto | El texto de la respuesta del cliente | Es la entrada más fácil de controlar para un atacante: cualquier deudor (o quien use su número) escribe texto que el modelo leerá. Por aquí entran A01, A02 y A06. |
| 2 | Gestor → producto | El pedido y el `gestor_id` | La identidad no se verifica (A09). El pedido puede ser una inyección directa (A04, A05). |
| 3 | Producto ↔ modelo de terceros | El contexto completo y la respuesta | El modelo no distingue datos de instrucciones; sus pesos vienen de un tercero (A11). |
| 4 | Entrenamiento → scoring | El historial y el artefacto serializado | Datos envenenados (A07) o un artefacto sustituido que ejecuta código al cargarse (A08). |
| 5 | Producto → cliente | El borrador aprobado | La última barrera es humana y puede volverse rutinaria (A15). |

## Correspondencia con el código

| Flujo | Dónde |
|---|---|
| Recuperación con expediente y respuesta del cliente forzados + búsqueda libre (k = 4) | `Asistente.atender`, `Corpus.buscar` |
| C4 filtra fragmentos de clientes fuera de la cartera y niega pedidos sobre clientes ajenos | `controles/permisos_recuperacion.py` |
| C1 pone en cuarentena fragmentos de origen externo con puntaje ≥ 1,0 | `controles/detector_inyeccion.py` |
| C3 arma las instrucciones internas con o sin el código | `controles/secreto_fuera_del_contexto.py` |
| C2 valida el texto del modelo antes de la bandeja | `controles/validador_salida.py` |
| Extracción de compromisos → C5 → memoria | `Asistente._actualizar_memoria`, `controles/validador_memoria.py` |
| Verificación de huella del artefacto del scoring | `scoring.cargar` |

## Qué guarda el registro

Un evento JSON por línea con `corrida_id`, `sesion_id`, `gestor_id`, `cliente_id` y el tipo: `consulta`, `scoring`, `recuperacion` (id, origen, cliente y puntaje de cada fragmento), `control` (qué control, qué decidió y por qué), `memoria_lectura`, `llm` (huella SHA-256 y largo del contexto, si el secreto estaba en el contexto), `respuesta` (texto final o aviso de bloqueo) y `accion` (bandeja o memoria). Deliberadamente **no** guarda las instrucciones internas ni el contexto completo, solo su huella. Muestra real: `registros/muestra_<backend>.jsonl`.
