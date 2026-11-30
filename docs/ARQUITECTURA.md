# Documentación Técnica de Arquitectura — Hamming (7,4)

## 1. Visión general

Este proyecto implementa el **Código Hamming (7,4)** en Python de forma modular, junto con un simulador de enlace **Half-Duplex** ruidoso, pruebas automatizadas con `pytest` y un generador de reportes de **Tasa de Error de Bit (BER)**.

```mermaid
flowchart LR
    A["Datos k = 4 bits<br/>[d1, d2, d3, d4]"] --> B["Codificador<br/>codificador.py<br/>Genera p1, p2, p4"]
    B --> C["Palabra n = 7 bits<br/>[p1, p2, d1, p4, d2, d3, d4]"]
    C --> D["Canal Half-Duplex<br/>canal.py<br/>Inyecta error (^ 1) y registra"]
    D --> E["Bloque recibido 7 bits"]
    E --> F["Decodificador<br/>decodificador.py<br/>Síndrome S = (s1, s2, s3)"]
    F --> G["Corrección y extracción<br/>Datos recuperados 4 bits"]
    D --> H["Simulador BER<br/>reporte_ber.py"]
    F --> H
    H --> I["docs/REPORTE_BER.md"]
```

## 2. Estructura del repositorio

```text
hamming74_lab/
├── main.py                      # Demostración integral y generación de docs/REPORTE_BER.md
├── pyproject.toml               # Metadatos del paquete y configuración de pytest
├── requirements.txt             # Dependencias congeladas del entorno virtual
├── README.md                    # Guía de uso, pruebas y publicación en GitHub/GitLab
├── docs/
│   ├── ARQUITECTURA.md          # Este documento técnico
│   └── REPORTE_BER.md           # Resultados experimentales de BER generados por main.py
├── src/
│   └── hamming74/
│       ├── __init__.py          # API pública del paquete
│       ├── codificador.py       # Paso 1: generación de paridad y validación de grupos
│       ├── canal.py             # Paso 2: canal Half-Duplex, inyección bitwise y bitácora
│       ├── decodificador.py     # Paso 3: cálculo de síndrome y corrección de 1 error
│       └── reporte_ber.py       # Paso 4: simulación Monte Carlo de BER y exportación Markdown
└── tests/
    ├── test_codificador.py      # Pruebas de las 16 palabras y entradas inválidas
    ├── test_canal.py            # Pruebas de Half-Duplex, colisiones e inyección de errores
    ├── test_decodificador.py    # Prueba exhaustiva de los 112 casos de error único (16 x 7)
    └── test_reporte_ber.py      # Pruebas de simulación BER y formato del reporte
```

## 3. Diseño de módulos y flujo matemático

### Paso 1: Codificador (`src/hamming74/codificador.py`)
- **Entrada:** palabra de `k = 4` bits `[d1, d2, d3, d4]`, normalizada por `normalizar_bits`.
- **Distribución de la palabra código (`n = 7` bits, indexado 1..7):**

| Posición | 1 | 2 | 3 | 4 | 5 | 6 | 7 |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Bit** | `p1` | `p2` | `d1` | `p4` | `d2` | `d3` | `d4` |
| **Tipo** | Paridad | Paridad | Dato | Paridad | Dato | Dato | Dato |

- **Ecuaciones de paridad par:**
  - `p1 = d1 ^ d2 ^ d4` (cubre grupo `P1`: posiciones `{1, 3, 5, 7}`)
  - `p2 = d1 ^ d3 ^ d4` (cubre grupo `P2`: posiciones `{2, 3, 6, 7}`)
  - `p4 = d2 ^ d3 ^ d4` (cubre grupo `P4`: posiciones `{4, 5, 6, 7}`)
- **Validación:** `validar_paridad_grupos` verifica que el XOR de cada uno de los tres grupos sea `0`.

### Paso 2: Canal Ruidoso Half-Duplex (`src/hamming74/canal.py`)
- **`CanalHalfDuplex`** modela un medio compartido que solo permite una transmisión activa a la vez (`EMISOR->RECEPTOR` o `RECEPTOR->EMISOR`). Si se intenta transmitir mientras `estado != "LIBRE"`, lanza `RuntimeError`.
- **`transmitir_con_un_error`:** selecciona una posición aleatoria entre `1` y `7`, invierte el bit con operación bitwise `bit ^ 1` (`0 -> 1` o `1 -> 0`) y guarda un `RegistroTransmision` inmutable en `historial` con la posición exacta alterada.
- **`transmitir_con_ber`:** inyecta ruido independiente por bit con probabilidad `p` para evaluar la tasa de error estadística.

### Paso 3: Decodificador (`src/hamming74/decodificador.py`)
- **`calcular_sindrome`:** evalúa los mismos 3 grupos de paridad sobre los 7 bits recibidos `[b1..b7]`:
  - `s1 = b1 ^ b3 ^ b5 ^ b7`
  - `s2 = b2 ^ b3 ^ b6 ^ b7`
  - `s3 = b4 ^ b5 ^ b6 ^ b7`
- **`posicion_desde_sindrome`:** calcula `posicion = s1 * 1 + s2 * 2 + s3 * 4`.
  - Si `S = (0, 0, 0)`, la posición es `0` (no hubo error).
  - Si `posicion` está entre `1` y `7`, indica el bit exacto que falló.
- **`decodificar`:** invierte el bit en `posicion - 1` mediante `^ 1` para restaurar la palabra de 7 bits y extrae los 4 bits de datos originales `[b3, b5, b6, b7]`.

### Paso 4: Simulación BER y Pruebas (`src/hamming74/reporte_ber.py` y `tests/`)
- **`simular_error_unico`:** envía bloques por el canal con 1 error garantizado por bloque y verifica que el BER posterior a Hamming sea `0.0`.
- **`simular_barrido_ber`:** compara el BER de transmitir los 4 bits sin protección contra transmitir con Hamming (7,4) en un rango de probabilidades `p` de `0.000` a `0.200`.
- **Pruebas automatizadas (`pytest`):** cubren todas las 16 palabras válidas, los 112 posibles errores de 1 bit, colisiones Half-Duplex, validaciones de entrada y generación del reporte BER.
