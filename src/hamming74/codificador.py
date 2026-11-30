"""Módulo codificador para el Código Hamming (7,4) con paridad par."""

from __future__ import annotations

from collections.abc import Sequence

# Índices (base 0) correspondientes a las posiciones 1-indexadas de Hamming (7,4):
# Posición 1 (índice 0): p1 -> cubre posiciones {1, 3, 5, 7}
# Posición 2 (índice 1): p2 -> cubre posiciones {2, 3, 6, 7}
# Posición 4 (índice 3): p4 -> cubre posiciones {4, 5, 6, 7}
GRUPOS_PARIDAD: dict[str, tuple[int, ...]] = {
    "P1": (0, 2, 4, 6),
    "P2": (1, 2, 5, 6),
    "P4": (3, 4, 5, 6),
}

INDICES_DATOS: tuple[int, ...] = (2, 4, 5, 6)


def normalizar_bits(bits: str | Sequence[int], longitud_esperada: int) -> list[int]:
    """Valida y convierte una cadena binaria o secuencia de enteros a una lista de 0s y 1s."""
    if isinstance(bits, str):
        texto = bits.strip()
        if len(texto) != longitud_esperada:
            raise ValueError(
                f"Se esperaban exactamente {longitud_esperada} bits, se recibieron {len(texto)}."
            )
        if any(c not in ("0", "1") for c in texto):
            raise ValueError("La cadena de bits solo puede contener los caracteres '0' y '1'.")
        return [int(c) for c in texto]

    if isinstance(bits, Sequence) and not isinstance(bits, (bytes, bytearray)):
        if len(bits) != longitud_esperada:
            raise ValueError(
                f"Se esperaban exactamente {longitud_esperada} bits, se recibieron {len(bits)}."
            )
        resultado: list[int] = []
        for valor in bits:
            if isinstance(valor, bool) or not isinstance(valor, int) or valor not in (0, 1):
                raise ValueError(f"Bit inválido: {valor!r}. Solo se permiten los enteros 0 o 1.")
            resultado.append(valor)
        return resultado

    raise TypeError("La entrada debe ser una cadena binaria (str) o una secuencia de enteros.")


def bits_a_texto(bits: Sequence[int]) -> str:
    """Convierte una secuencia de bits [0, 1, ...] en una cadena legible '01...'."""
    return "".join(str(b) for b in bits)


def codificar(datos: str | Sequence[int]) -> list[int]:
    """Codifica una palabra de k = 4 bits [d1, d2, d3, d4] en n = 7 bits Hamming (7,4)."""
    d1, d2, d3, d4 = normalizar_bits(datos, 4)

    # Bits de paridad par en posiciones 1, 2 y 4
    p1 = d1 ^ d2 ^ d4
    p2 = d1 ^ d3 ^ d4
    p4 = d2 ^ d3 ^ d4

    return [p1, p2, d1, p4, d2, d3, d4]


def validar_paridad_grupos(palabra_codigo: str | Sequence[int]) -> dict[str, object]:
    """Valida que los 3 grupos de paridad par de una palabra de 7 bits cumplan paridad par."""
    bits = normalizar_bits(palabra_codigo, 7)
    grupos: dict[str, bool] = {}

    for nombre, indices in GRUPOS_PARIDAD.items():
        xor_grupo = 0
        for idx in indices:
            xor_grupo ^= bits[idx]
        grupos[nombre] = xor_grupo == 0

    return {
        "valida": all(grupos.values()),
        "grupos": grupos,
    }
