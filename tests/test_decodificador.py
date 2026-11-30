"""Pruebas unitarias para el decodificador Hamming (7,4) y cálculo de síndrome."""

import pytest

from hamming74.codificador import codificar
from hamming74.decodificador import (
    calcular_sindrome,
    decodificar,
    posicion_desde_sindrome,
)


def test_decodificar_sin_errores_para_las_16_palabras() -> None:
    for valor in range(16):
        datos = [int(b) for b in f"{valor:04b}"]
        palabra = codificar(datos)
        resultado = decodificar(palabra)

        assert resultado.sindrome == (0, 0, 0)
        assert resultado.posicion_error == 0
        assert resultado.error_corregido is False
        assert resultado.palabra_corregida == palabra
        assert resultado.datos_recuperados == datos


def test_exhaustivo_112_casos_error_unico() -> None:
    """Verifica todas las 16 palabras de 4 bits con error en cada una de las 7 posiciones."""
    for valor in range(16):
        datos = [int(b) for b in f"{valor:04b}"]
        palabra_valida = codificar(datos)

        for posicion in range(1, 8):
            palabra_corrupta = list(palabra_valida)
            palabra_corrupta[posicion - 1] ^= 1

            resultado = decodificar(palabra_corrupta)
            assert resultado.posicion_error == posicion
            assert resultado.error_corregido is True
            assert resultado.palabra_corregida == palabra_valida
            assert resultado.datos_recuperados == datos


def test_calcular_sindrome_y_posicion_mapeo_directo() -> None:
    palabra = codificar("1011")  # [0, 1, 1, 0, 0, 1, 1]
    corrupta = list(palabra)
    corrupta[4] ^= 1  # posición 5 = 1 + 4 -> síndrome (1, 0, 1)

    sindrome = calcular_sindrome(corrupta)
    assert sindrome == (1, 0, 1)
    assert posicion_desde_sindrome(sindrome) == 5


def test_sindrome_invalido_lanza_error() -> None:
    with pytest.raises(ValueError):
        posicion_desde_sindrome((0, 2, 1))
