"""Script principal de demostración y generación del reporte BER para Hamming (7,4)."""

from __future__ import annotations

from pathlib import Path
import sys

RAIZ = Path(__file__).resolve().parent
SRC = RAIZ / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from hamming74 import (  # noqa: E402
    CanalHalfDuplex,
    bits_a_texto,
    codificar,
    decodificar,
    generar_markdown_ber,
    simular_barrido_ber,
    simular_error_unico,
    validar_paridad_grupos,
)


def ejecutar_demo() -> None:
    """Ejecuta una demostración paso a paso de los 3 módulos del laboratorio."""
    datos_ejemplo = "1011"
    palabra = codificar(datos_ejemplo)
    validacion = validar_paridad_grupos(palabra)

    print("=== PASO 1: CODIFICADOR HAMMING (7,4) ===")
    print(f"Datos originales (k = 4): {datos_ejemplo}")
    print(f"Palabra codigo   (n = 7): {bits_a_texto(palabra)}")
    print(
        f"Paridad de grupos       : valida={validacion['valida']}, "
        f"grupos={validacion['grupos']}"
    )

    canal = CanalHalfDuplex(seed=7)
    trama = canal.transmitir_con_un_error(palabra, direccion="EMISOR->RECEPTOR")

    print("\n=== PASO 2: CANAL RUIDOSO HALF-DUPLEX ===")
    print(f"Trama #{trama.numero_trama} ({trama.direccion})")
    print(f"Palabra enviada         : {bits_a_texto(trama.palabra_original)}")
    print(f"Palabra recibida        : {bits_a_texto(trama.palabra_recibida)}")
    print(
        f"Posicion alterada       : {trama.posiciones_alteradas[0]} "
        f"({trama.bit_original} -> {trama.bit_alterado})"
    )

    resultado = decodificar(trama.palabra_recibida)
    print("\n=== PASO 3: DECODIFICADOR Y SINDROME ===")
    print(f"Vector sindrome S       : {resultado.sindrome}")
    print(f"Posicion detectada      : {resultado.posicion_error}")
    print(f"Palabra corregida       : {bits_a_texto(resultado.palabra_corregida)}")
    print(f"Datos recuperados       : {bits_a_texto(resultado.datos_recuperados)}")


def generar_reporte() -> Path:
    """Ejecuta las simulaciones BER y escribe docs/REPORTE_BER.md."""
    resultado_unico = simular_error_unico(num_bloques=2000, seed=42)
    resultados_barrido = simular_barrido_ber(num_bloques=5000, seed=42)
    contenido_md = generar_markdown_ber(resultado_unico, resultados_barrido)

    ruta_docs = RAIZ / "docs"
    ruta_docs.mkdir(parents=True, exist_ok=True)
    ruta_reporte = ruta_docs / "REPORTE_BER.md"
    ruta_reporte.write_text(contenido_md, encoding="utf-8")

    print("\n=== PASO 4: REPORTE BER ===")
    print(
        f"Error unico ({resultado_unico.num_bloques} bloques): "
        f"BER canal={resultado_unico.ber_canal:.6f} -> "
        f"BER Hamming={resultado_unico.ber_post_hamming:.6f} "
        f"({resultado_unico.bloques_recuperados}/{resultado_unico.num_bloques} recuperados)"
    )
    print(f"Reporte guardado en     : {ruta_reporte}")
    return ruta_reporte


if __name__ == "__main__":
    ejecutar_demo()
    generar_reporte()
