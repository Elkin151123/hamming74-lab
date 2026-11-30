"""Módulo decodificador para Hamming (7,4) mediante cálculo de síndrome."""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass

from .codificador import GRUPOS_PARIDAD, INDICES_DATOS, normalizar_bits


@dataclass(frozen=True)
class ResultadoDecodificacion:
    """Resultado completo de decodificar una palabra recibida de 7 bits."""

    palabra_recibida: list[int]
    sindrome: tuple[int, int, int]
    posicion_error: int
    palabra_corregida: list[int]
    datos_recuperados: list[int]
    error_corregido: bool


def calcular_sindrome(palabra_recibida: str | Sequence[int]) -> tuple[int, int, int]:
    """Calcula el vector síndrome S = (s1, s2, s3) para un bloque de 7 bits."""
    bits = normalizar_bits(palabra_recibida, 7)

    valores: list[int] = []
    for clave in ("P1", "P2", "P4"):
        paridad = 0
        for idx in GRUPOS_PARIDAD[clave]:
            paridad ^= bits[idx]
        valores.append(paridad)

    return (valores[0], valores[1], valores[2])


def posicion_desde_sindrome(sindrome: tuple[int, int, int]) -> int:
    """Convierte el vector síndrome (s1, s2, s3) en la posición 1-indexada del error (0 si no hay)."""
    s1, s2, s3 = sindrome
    for bit in (s1, s2, s3):
        if bit not in (0, 1):
            raise ValueError(f"Componente de síndrome inválido: {bit!r}. Debe ser 0 o 1.")
    return s1 * 1 + s2 * 2 + s3 * 4


def decodificar(palabra_recibida: str | Sequence[int]) -> ResultadoDecodificacion:
    """Detecta y corrige hasta 1 error de bit en una palabra Hamming (7,4) y extrae los 4 datos."""
    recibida = normalizar_bits(palabra_recibida, 7)
    sindrome = calcular_sindrome(recibida)
    posicion_error = posicion_desde_sindrome(sindrome)

    corregida = list(recibida)
    if posicion_error != 0:
        corregida[posicion_error - 1] ^= 1

    datos_recuperados = [corregida[idx] for idx in INDICES_DATOS]

    return ResultadoDecodificacion(
        palabra_recibida=recibida,
        sindrome=sindrome,
        posicion_error=posicion_error,
        palabra_corregida=corregida,
        datos_recuperados=datos_recuperados,
        error_corregido=posicion_error != 0,
    )
