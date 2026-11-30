"""Pruebas unitarias para la simulación y reporte de BER."""

from hamming74.reporte_ber import (
    generar_markdown_ber,
    simular_barrido_ber,
    simular_error_unico,
)


def test_simular_error_unico_recupera_100_por_ciento() -> None:
    res = simular_error_unico(num_bloques=500, seed=42)
    assert res.num_bloques == 500
    assert res.errores_en_canal == 500
    assert res.errores_post_decodificacion == 0
    assert res.bloques_recuperados == 500
    assert res.ber_post_hamming == 0.0


def test_simular_barrido_ber_mejora_con_ruido_bajo() -> None:
    filas = simular_barrido_ber(probabilidades=(0.0, 0.01, 0.02), num_bloques=2000, seed=42)
    assert len(filas) == 3

    fila_cero = filas[0]
    assert fila_cero.ber_sin_codigo == 0.0
    assert fila_cero.ber_con_hamming == 0.0

    fila_uno_por_ciento = filas[1]
    assert fila_uno_por_ciento.ber_con_hamming < fila_uno_por_ciento.ber_sin_codigo
    assert fila_uno_por_ciento.reduccion_porcentual > 0.0


def test_generar_markdown_ber_incluye_tablas_y_metricas() -> None:
    res_unico = simular_error_unico(num_bloques=100, seed=7)
    barrido = simular_barrido_ber(probabilidades=(0.0, 0.01), num_bloques=200, seed=7)
    md = generar_markdown_ber(res_unico, barrido)

    assert "# Reporte de Tasa de Error de Bit (BER)" in md
    assert "| Probabilidad de error del canal (`p`) |" in md
    assert "0.010" in md
