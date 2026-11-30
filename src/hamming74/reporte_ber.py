"""Simulación de tasa de error de bit (BER) y generación de reporte en Markdown."""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass
import random

from .canal import CanalHalfDuplex
from .codificador import codificar
from .decodificador import decodificar


@dataclass(frozen=True)
class ResultadoErrorUnico:
    """Resumen estadístico al inyectar exactamente 1 error aleatorio por bloque de 7 bits."""

    num_bloques: int
    bits_datos_totales: int
    bits_canal_totales: int
    errores_en_canal: int
    errores_post_decodificacion: int
    bloques_recuperados: int
    ber_canal: float
    ber_post_hamming: float


@dataclass(frozen=True)
class FilaBarridoBER:
    """Comparativa de BER sin protección vs Hamming (7,4) para una probabilidad de ruido dada."""

    probabilidad_canal: float
    num_bloques: int
    bits_datos_totales: int
    errores_sin_codigo: int
    errores_con_hamming: int
    ber_sin_codigo: float
    ber_con_hamming: float
    reduccion_porcentual: float


def _generar_bloques_aleatorios(num_bloques: int, rng: random.Random) -> list[list[int]]:
    """Genera una lista de palabras aleatorias de 4 bits."""
    if num_bloques <= 0:
        raise ValueError("El número de bloques debe ser mayor que cero.")
    return [[rng.randint(0, 1) for _ in range(4)] for _ in range(num_bloques)]


def simular_error_unico(num_bloques: int = 2000, seed: int = 42) -> ResultadoErrorUnico:
    """Simula bloques enviados con exactamente 1 error aleatorio y mide la recuperación."""
    rng = random.Random(seed)
    bloques = _generar_bloques_aleatorios(num_bloques, rng)
    canal = CanalHalfDuplex(seed=seed + 1)

    errores_en_canal = 0
    errores_post_decodificacion = 0
    bloques_recuperados = 0

    for datos in bloques:
        palabra = codificar(datos)
        trama = canal.transmitir_con_un_error(palabra)
        errores_en_canal += sum(
            1 for a, b in zip(trama.palabra_original, trama.palabra_recibida) if a != b
        )
        resultado = decodificar(trama.palabra_recibida)
        errores_bloque = sum(
            1 for a, b in zip(datos, resultado.datos_recuperados) if a != b
        )
        errores_post_decodificacion += errores_bloque
        if errores_bloque == 0:
            bloques_recuperados += 1

    bits_datos_totales = num_bloques * 4
    bits_canal_totales = num_bloques * 7

    return ResultadoErrorUnico(
        num_bloques=num_bloques,
        bits_datos_totales=bits_datos_totales,
        bits_canal_totales=bits_canal_totales,
        errores_en_canal=errores_en_canal,
        errores_post_decodificacion=errores_post_decodificacion,
        bloques_recuperados=bloques_recuperados,
        ber_canal=errores_en_canal / bits_canal_totales,
        ber_post_hamming=errores_post_decodificacion / bits_datos_totales,
    )


def simular_barrido_ber(
    probabilidades: Sequence[float] = (0.0, 0.005, 0.01, 0.02, 0.05, 0.10, 0.15, 0.20),
    num_bloques: int = 5000,
    seed: int = 42,
) -> list[FilaBarridoBER]:
    """Compara el BER sin codificación contra Hamming (7,4) bajo distintas tasas de ruido."""
    rng = random.Random(seed)
    bloques = _generar_bloques_aleatorios(num_bloques, rng)
    bits_datos_totales = num_bloques * 4
    filas: list[FilaBarridoBER] = []

    for indice, prob in enumerate(probabilidades):
        canal_sin_codigo = CanalHalfDuplex(seed=seed + 100 + indice)
        canal_hamming = CanalHalfDuplex(seed=seed + 200 + indice)

        errores_sin_codigo = 0
        errores_con_hamming = 0

        for datos in bloques:
            trama_directa = canal_sin_codigo.transmitir_con_ber(datos, prob)
            errores_sin_codigo += sum(
                1 for a, b in zip(datos, trama_directa.palabra_recibida) if a != b
            )

            palabra = codificar(datos)
            trama_codificada = canal_hamming.transmitir_con_ber(palabra, prob)
            resultado = decodificar(trama_codificada.palabra_recibida)
            errores_con_hamming += sum(
                1 for a, b in zip(datos, resultado.datos_recuperados) if a != b
            )

        ber_sin = errores_sin_codigo / bits_datos_totales
        ber_con = errores_con_hamming / bits_datos_totales
        reduccion = ((ber_sin - ber_con) / ber_sin * 100.0) if ber_sin > 0 else 0.0

        filas.append(
            FilaBarridoBER(
                probabilidad_canal=prob,
                num_bloques=num_bloques,
                bits_datos_totales=bits_datos_totales,
                errores_sin_codigo=errores_sin_codigo,
                errores_con_hamming=errores_con_hamming,
                ber_sin_codigo=ber_sin,
                ber_con_hamming=ber_con,
                reduccion_porcentual=reduccion,
            )
        )

    return filas


def generar_markdown_ber(
    resultado_unico: ResultadoErrorUnico,
    resultados_barrido: Sequence[FilaBarridoBER],
) -> str:
    """Genera un informe en Markdown con los resultados de la simulación BER."""
    lineas = [
        "# Reporte de Tasa de Error de Bit (BER) — Código Hamming (7,4)",
        "",
        "## 1. Escenario con 1 error aleatorio por bloque (Paso 2 + Paso 3)",
        "",
        f"- **Bloques simulados:** {resultado_unico.num_bloques}",
        f"- **Bits útiles transmitidos:** {resultado_unico.bits_datos_totales}",
        f"- **Bits totales en el canal (7 por bloque):** {resultado_unico.bits_canal_totales}",
        f"- **Errores inyectados en el canal:** {resultado_unico.errores_en_canal} (BER del canal: `{resultado_unico.ber_canal:.6f}`)",
        f"- **Errores después de decodificar con Hamming (7,4):** {resultado_unico.errores_post_decodificacion}",
        f"- **BER final con Hamming (7,4):** `{resultado_unico.ber_post_hamming:.6f}`",
        f"- **Bloques recuperados al 100%:** {resultado_unico.bloques_recuperados} / {resultado_unico.num_bloques}",
        "",
        "> Conclusión del escenario de error único: El código Hamming (7,4) corrige el **100%** de los errores simples (1 bit alterado por palabra de 7 bits), reduciendo la tasa de error final a **0**.",
        "",
        "## 2. Barrido de ruido probabilístico (Sin código vs Hamming (7,4))",
        "",
        "| Probabilidad de error del canal (`p`) | Errores sin código | BER sin código | Errores con Hamming (7,4) | BER con Hamming (7,4) | Reducción de error |",
        "| :---: | :---: | :---: | :---: | :---: | :---: |",
    ]

    for fila in resultados_barrido:
        reduccion_txt = (
            "N/A (sin ruido)"
            if fila.ber_sin_codigo == 0
            else f"{fila.reduccion_porcentual:+.2f}%"
        )
        lineas.append(
            f"| {fila.probabilidad_canal:.3f} | {fila.errores_sin_codigo} | {fila.ber_sin_codigo:.6f} | "
            f"{fila.errores_con_hamming} | {fila.ber_con_hamming:.6f} | {reduccion_txt} |"
        )

    lineas.extend(
        [
            "",
            "## 3. Interpretación técnica",
            "",
            "- **Bajo ruido moderado (`p` entre `0.005` y `0.05`):** La probabilidad de que ocurran 2 o más errores dentro de la misma palabra de 7 bits es baja, por lo que Hamming (7,4) corrige la gran mayoría de fallos y reduce drásticamente el BER frente a transmitir los 4 bits sin protección.",
            "- **Bajo ruido muy alto (`p >= 0.15`):** Aumenta la frecuencia de bloques con 2 o más bits alterados simultáneamente. Como Hamming (7,4) tiene distancia mínima $d_{min} = 3$, solo garantiza corregir **1 error por bloque**; cuando hay 2 o más errores en el mismo bloque, la corrección puede apuntar a un bit equivocado.",
            "",
        ]
    )

    return "\n".join(lineas)
