# Laboratorio Práctico: Código Hamming (7,4) y Simulación de Canal

Implementación modular en Python del **Código Hamming (7,4)** junto con un simulador de canal ruidoso **Half-Duplex**, cálculo del vector síndrome para detección y corrección de errores de 1 bit, pruebas unitarias automatizadas con `pytest` (incluyendo integración continua en GitHub Actions) y análisis experimental de la **Tasa de Error de Bit (BER)**.

## Entregables del laboratorio

| Paso | Módulo / Archivo | Descripción |
| :--- | :--- | :--- |
| **Paso 1 — Codificador** | [`src/hamming74/codificador.py`](src/hamming74/codificador.py) | Toma palabras de `k = 4` bits, calcula `r = 3` bits de paridad par en posiciones 1, 2 y 4, produce la palabra de `n = 7` bits y valida la paridad de los 3 grupos. |
| **Paso 2 — Canal Ruidoso** | [`src/hamming74/canal.py`](src/hamming74/canal.py) | Simula transmisión en canal **Half-Duplex** (con control de colisiones), inyecta error bitwise (`0 -> 1` o `1 -> 0`) y registra la posición alterada. |
| **Paso 3 — Decodificador** | [`src/hamming74/decodificador.py`](src/hamming74/decodificador.py) | Calcula el vector síndrome `S = (s1, s2, s3)`, identifica la posición exacta del error e invierte el bit para restaurar los 4 bits originales. |
| **Paso 4 — Reporte BER** | [`docs/REPORTE_BER.md`](docs/REPORTE_BER.md) / [`docs/Reporte_BER_Hamming74.pdf`](docs/Reporte_BER_Hamming74.pdf) | Simula transmisión de bloques con error único y barrido probabilístico de ruido, comparando BER sin código vs Hamming (7,4). |
| **Pruebas automatizadas** | [`tests/`](tests/) / [`.github/workflows/tests.yml`](.github/workflows/tests.yml) | Suite de 19 pruebas unitarias en `pytest` que cubre las 16 palabras válidas, los 112 casos de error de 1 bit, canal Half-Duplex y reporte BER. |
| **Arquitectura** | [`docs/ARQUITECTURA.md`](docs/ARQUITECTURA.md) / [`docs/Documentacion_Arquitectura_Hamming74.pdf`](docs/Documentacion_Arquitectura_Hamming74.pdf) | Documentación técnica de arquitectura, diagrama de flujo, esquema de posiciones y ecuaciones de paridad/síndrome. |

## Resumen de resultados verificados

- **Pruebas unitarias (`pytest -v`):** `19 passed` (incluye prueba exhaustiva de las 16 palabras × 7 posiciones de error = 112 casos).
- **Escenario de 1 error aleatorio por bloque (`2,000` bloques / `8,000` bits de datos):**
  - BER del canal antes de decodificar: `0.142857` (`2,000` bits alterados en `14,000` transmitidos)
  - BER final después de Hamming (7,4): `0.000000` (`2,000 / 2,000` bloques recuperados al 100%)
- **Barrido de ruido probabilístico (`5,000` bloques por nivel):**
  - Con `p = 0.005`: reducción de error de `+96.04%` (`BER 0.005050 -> 0.000200`)
  - Con `p = 0.010`: reducción de error de `+90.69%` (`BER 0.010200 -> 0.000950`)
  - Con `p = 0.020`: reducción de error de `+81.82%` (`BER 0.020900 -> 0.003800`)

## Ejecución local (Windows PowerShell)

```powershell
# 1. Crear entorno virtual e instalar dependencias
python -m venv .venv
.\.venv\Scripts\pip.exe install -r requirements.txt

# 2. Ejecutar demostración paso a paso y regenerar docs/REPORTE_BER.md
.\.venv\Scripts\python.exe main.py

# 3. Ejecutar pruebas unitarias automatizadas
.\.venv\Scripts\pytest.exe -v
```
