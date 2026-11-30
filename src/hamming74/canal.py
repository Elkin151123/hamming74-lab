"""Simulación de canal ruidoso Half-Duplex con inyección de errores bit a bit."""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass
import random

from .codificador import normalizar_bits

DIRECCIONES_VALIDAS = ("EMISOR->RECEPTOR", "RECEPTOR->EMISOR")


@dataclass(frozen=True)
class RegistroTransmision:
    """Registro de una trama enviada a través del canal Half-Duplex."""

    numero_trama: int
    direccion: str
    palabra_original: list[int]
    palabra_recibida: list[int]
    hubo_error: bool
    posiciones_alteradas: list[int]
    bit_original: int | None
    bit_alterado: int | None


class CanalHalfDuplex:
    """Canal de comunicación Half-Duplex que permite un único sentido de transmisión a la vez."""

    def __init__(self, seed: int | None = None) -> None:
        self.estado: str = "LIBRE"
        self.historial: list[RegistroTransmision] = []
        self._rng = random.Random(seed)
        self._contador_tramas: int = 0

    def adquirir_canal(self, direccion: str) -> None:
        """Toma el control exclusivo del canal en la dirección indicada."""
        if direccion not in DIRECCIONES_VALIDAS:
            raise ValueError(
                f"Dirección inválida: {direccion!r}. Use una de {DIRECCIONES_VALIDAS}."
            )
        if self.estado != "LIBRE":
            raise RuntimeError(
                f"Colisión Half-Duplex: el canal está ocupado en estado '{self.estado}'."
            )
        self.estado = "TRANSMITIENDO_IDA" if direccion == "EMISOR->RECEPTOR" else "TRANSMITIENDO_VUELTA"

    def liberar_canal(self) -> None:
        """Libera el canal para permitir la siguiente transmisión."""
        self.estado = "LIBRE"

    def _preparar_transmision(
        self, palabra_codigo: str | Sequence[int], direccion: str, longitud: int
    ) -> list[int]:
        """Valida los bits, adquiere el canal Half-Duplex y devuelve una copia mutable."""
        bits = normalizar_bits(palabra_codigo, longitud)
        self.adquirir_canal(direccion)
        return list(bits)

    def _registrar(
        self,
        direccion: str,
        original: list[int],
        recibida: list[int],
        posiciones_alteradas: list[int],
    ) -> RegistroTransmision:
        """Crea el registro de transmisión, actualiza el historial y libera el canal."""
        self._contador_tramas += 1
        bit_original = None
        bit_alterado = None
        if len(posiciones_alteradas) == 1:
            idx = posiciones_alteradas[0] - 1
            bit_original = original[idx]
            bit_alterado = recibida[idx]

        registro = RegistroTransmision(
            numero_trama=self._contador_tramas,
            direccion=direccion,
            palabra_original=list(original),
            palabra_recibida=list(recibida),
            hubo_error=len(posiciones_alteradas) > 0,
            posiciones_alteradas=list(posiciones_alteradas),
            bit_original=bit_original,
            bit_alterado=bit_alterado,
        )
        self.historial.append(registro)
        return registro

    def transmitir_con_un_error(
        self,
        palabra_codigo: str | Sequence[int],
        direccion: str = "EMISOR->RECEPTOR",
        posicion_forzada: int | None = None,
    ) -> RegistroTransmision:
        """Transmite un bloque de 7 bits inyectando exactamente 1 error bitwise (0->1 o 1->0)."""
        original = self._preparar_transmision(palabra_codigo, direccion, 7)
        try:
            if posicion_forzada is not None:
                if not 1 <= posicion_forzada <= 7:
                    raise ValueError("La posición forzada debe estar entre 1 y 7.")
                posicion = posicion_forzada
            else:
                posicion = self._rng.randint(1, 7)

            recibida = list(original)
            recibida[posicion - 1] ^= 1
            return self._registrar(direccion, original, recibida, [posicion])
        finally:
            self.liberar_canal()

    def transmitir_con_ber(
        self,
        palabra_codigo: str | Sequence[int],
        probabilidad_error_bit: float,
        direccion: str = "EMISOR->RECEPTOR",
    ) -> RegistroTransmision:
        """Transmite un bloque invirtiendo cada bit independientemente con probabilidad p."""
        if not 0.0 <= probabilidad_error_bit <= 1.0:
            raise ValueError("La probabilidad de error de bit debe estar entre 0.0 y 1.0.")

        bits = normalizar_bits(palabra_codigo, len(palabra_codigo))
        if len(bits) == 0:
            raise ValueError("La palabra a transmitir no puede estar vacía.")

        self.adquirir_canal(direccion)
        try:
            recibida = list(bits)
            posiciones_alteradas: list[int] = []
            for idx in range(len(recibida)):
                if self._rng.random() < probabilidad_error_bit:
                    recibida[idx] ^= 1
                    posiciones_alteradas.append(idx + 1)

            return self._registrar(direccion, bits, recibida, posiciones_alteradas)
        finally:
            self.liberar_canal()
