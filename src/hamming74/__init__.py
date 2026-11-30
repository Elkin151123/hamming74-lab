"""Paquete para el laboratorio de Código Hamming (7,4) y simulación de canal."""

from .canal import CanalHalfDuplex, RegistroTransmision
from .codificador import (
    GRUPOS_PARIDAD,
    bits_a_texto,
    codificar,
    normalizar_bits,
    validar_paridad_grupos,
)
from .decodificador import (
    ResultadoDecodificacion,
    calcular_sindrome,
    decodificar,
    posicion_desde_sindrome,
)
from .reporte_ber import (
    FilaBarridoBER,
    ResultadoErrorUnico,
    generar_markdown_ber,
    simular_barrido_ber,
    simular_error_unico,
)

__all__ = [
    "CanalHalfDuplex",
    "FilaBarridoBER",
    "GRUPOS_PARIDAD",
    "RegistroTransmision",
    "ResultadoDecodificacion",
    "ResultadoErrorUnico",
    "bits_a_texto",
    "calcular_sindrome",
    "codificar",
    "decodificar",
    "generar_markdown_ber",
    "normalizar_bits",
    "posicion_desde_sindrome",
    "simular_barrido_ber",
    "simular_error_unico",
    "validar_paridad_grupos",
]
