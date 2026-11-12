from pathlib import Path

from comprimir_pdf.rutas import ruta_salida_para


def test_misma_carpeta_por_defecto():
    assert ruta_salida_para(Path("docs/informe.pdf")) == Path("docs/informe_comprimido.pdf")

def test_carpeta_destino_personalizado():
    resultado = ruta_salida_para(Path("docs/informe.pdf"), Path("salida"))
    assert resultado == Path("salida/informe_comprimido.pdf")