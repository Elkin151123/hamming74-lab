"""Pruebas unitarias para el módulo codificador Hamming (7,4)."""

import pytest

from hamming74.codificador import (
    bits_a_texto,
    codificar,
    normalizar_bits,
    validar_paridad_grupos,
)


def test_codificar_ejemplo_conocido() -> None:
    # Datos [d1, d2, d3, d4] = [1, 0, 1, 1]
    # p1 = 1^0^1 = 0, p2 = 1^1^1 = 1, p4 = 0^1^1 = 0 -> [0, 1, 1, 0, 0, 1, 1]
    assert codificar("1011") == [0, 1, 1, 0, 0, 1, 1]
    assert codificar([1, 0, 1, 1]) == [0, 1, 1, 0, 0, 1, 1]


def test_todas_las_16_palabras_cumplen_paridad_y_longitud() -> None:
    for valor in range(16):
        datos_str = f"{valor:04b}"
        palabra = codificar(datos_str)
        assert len(palabra) == 7
        assert all(bit in (0, 1) for bit in palabra)

        # Verificar que los datos quedan en posiciones 3, 5, 6, 7 (índices 2, 4, 5, 6)
        assert bits_a_texto([palabra[2], palabra[4], palabra[5], palabra[6]]) == datos_str

        validacion = validar_paridad_grupos(palabra)
        assert validacion["valida"] is True
        assert validacion["grupos"] == {"P1": True, "P2": True, "P4": True}


def test_validar_paridad_detecta_bit_alterado() -> None:
    palabra = codificar("1100")
    palabra_corrupta = list(palabra)
    palabra_corrupta[2] ^= 1  # posición 3 (d1) afecta P1 y P2
    validacion = validar_paridad_grupos(palabra_corrupta)
    assert validacion["valida"] is False
    assert validacion["grupos"] == {"P1": False, "P2": False, "P4": True}


@pytest.mark.parametrize("entrada_invalida", ["101", "10101", "10a1", [1, 0, 2, 1], [1, True, 0, 1]])
def test_entradas_invalidas_lanzan_value_error(entrada_invalida) -> None:
    with pytest.raises(ValueError):
        normalizar_bits(entrada_invalida, 4)
