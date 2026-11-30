# Reporte de Tasa de Error de Bit (BER) — Código Hamming (7,4)

## 1. Escenario con 1 error aleatorio por bloque (Paso 2 + Paso 3)

- **Bloques simulados:** 2000
- **Bits útiles transmitidos:** 8000
- **Bits totales en el canal (7 por bloque):** 14000
- **Errores inyectados en el canal:** 2000 (BER del canal: `0.142857`)
- **Errores después de decodificar con Hamming (7,4):** 0
- **BER final con Hamming (7,4):** `0.000000`
- **Bloques recuperados al 100%:** 2000 / 2000

> Conclusión del escenario de error único: El código Hamming (7,4) corrige el **100%** de los errores simples (1 bit alterado por palabra de 7 bits), reduciendo la tasa de error final a **0**.

## 2. Barrido de ruido probabilístico (Sin código vs Hamming (7,4))

| Probabilidad de error del canal (`p`) | Errores sin código | BER sin código | Errores con Hamming (7,4) | BER con Hamming (7,4) | Reducción de error |
| :---: | :---: | :---: | :---: | :---: | :---: |
| 0.000 | 0 | 0.000000 | 0 | 0.000000 | N/A (sin ruido) |
| 0.005 | 101 | 0.005050 | 4 | 0.000200 | +96.04% |
| 0.010 | 204 | 0.010200 | 19 | 0.000950 | +90.69% |
| 0.020 | 418 | 0.020900 | 76 | 0.003800 | +81.82% |
| 0.050 | 966 | 0.048300 | 397 | 0.019850 | +58.90% |
| 0.100 | 2031 | 0.101550 | 1423 | 0.071150 | +29.94% |
| 0.150 | 3008 | 0.150400 | 2530 | 0.126500 | +15.89% |
| 0.200 | 3970 | 0.198500 | 3831 | 0.191550 | +3.50% |

## 3. Interpretación técnica

- **Bajo ruido moderado (`p` entre `0.005` y `0.05`):** La probabilidad de que ocurran 2 o más errores dentro de la misma palabra de 7 bits es baja, por lo que Hamming (7,4) corrige la gran mayoría de fallos y reduce drásticamente el BER frente a transmitir los 4 bits sin protección.
- **Bajo ruido muy alto (`p >= 0.15`):** Aumenta la frecuencia de bloques con 2 o más bits alterados simultáneamente. Como Hamming (7,4) tiene distancia mínima $d_{min} = 3$, solo garantiza corregir **1 error por bloque**; cuando hay 2 o más errores en el mismo bloque, la corrección puede apuntar a un bit equivocado.
