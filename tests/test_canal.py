"""Pruebas unitarias para el módulo canal Half-Duplex."""

import pytest

from hamming74.canal import CanalHalfDuplex
from hamming74.codificador import codificar


def test_transmitir_con_un_error_invierte_un_bit_y_registra_posicion() -> None:
    canal = CanalHalfDuplex(seed=123)
    palabra = codificar("1010")
    trama = canal.transmitir_con_un_error(palabra)

    assert canal.estado == "LIBRE"
    assert trama.numero_trama == 1
    assert trama.direccion == "EMISOR->RECEPTOR"
    assert trama.hubo_error is True
    assert len(trama.posiciones_alteradas) == 1

    pos = trama.posiciones_alteradas[0]
    assert 1 <= pos <= 7
    assert trama.bit_original == palabra[pos - 1]
    assert trama.bit_alterado == (palabra[pos - 1] ^ 1)

    diferencias = [
        idx + 1
        for idx, (orig, rec) in enumerate(zip(trama.palabra_original, trama.palabra_recibida))
        if orig != rec
    ]
    assert diferencias == [pos]
    assert len(canal.historial) == 1


def test_transmitir_en_ambos_sentidos_secuencialmente_half_duplex() -> None:
    canal = CanalHalfDuplex(seed=5)
    palabra = codificar("0110")

    trama1 = canal.transmitir_con_un_error(palabra, direccion="EMISOR->RECEPTOR", posicion_forzada=2)
    trama2 = canal.transmitir_con_un_error(palabra, direccion="RECEPTOR->EMISOR", posicion_forzada=6)

    assert trama1.direccion == "EMISOR->RECEPTOR"
    assert trama2.direccion == "RECEPTOR->EMISOR"
    assert trama1.posiciones_alteradas == [2]
    assert trama2.posiciones_alteradas == [6]


def test_colision_half_duplex_lanza_runtime_error() -> None:
    canal = CanalHalfDuplex(seed=1)
    palabra = codificar("1111")

    canal.adquirir_canal("EMISOR->RECEPTOR")
    with pytest.raises(RuntimeError, match="Colisión Half-Duplex"):
        canal.transmitir_con_un_error(palabra, direccion="RECEPTOR->EMISOR")
    canal.liberar_canal()
    assert canal.estado == "LIBRE"


def test_transmitir_con_ber_extremos() -> None:
    canal = CanalHalfDuplex(seed=9)
    palabra = codificar("0011")

    sin_ruido = canal.transmitir_con_ber(palabra, 0.0)
    assert sin_ruido.hubo_error is False
    assert sin_ruido.palabra_recibida == palabra

    todo_ruido = canal.transmitir_con_ber(palabra, 1.0)
    assert todo_ruido.posiciones_alteradas == [1, 2, 3, 4, 5, 6, 7]
    assert todo_ruido.palabra_recibida == [b ^ 1 for b in palabra]
