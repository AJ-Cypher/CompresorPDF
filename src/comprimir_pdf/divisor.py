from io import BytesIO
from pathlib import Path

from pypdf import PdfReader, PdfWriter

def dividir_pdf(ruta_pdf: Path, limite_bytes: int) -> list[Path]:
    lector = PdfReader(ruta_pdf)
    total_paginas = len(lector.pages)

    rutas: list[Path] = []
    inicio = 0
    while inicio < total_paginas:
        cantidad = _paginas_que_caben(lector, inicio, total_paginas, limite_bytes)
        ruta = _ruta_de_parte(ruta_pdf, numero=len(rutas) + 1)
        _guardar_rango(lector, inicio, cantidad, ruta)
        rutas.append(ruta)
        inicio += cantidad
    return rutas

def _paginas_que_caben(
        lector: PdfReader,
        inicio: int,
        total_paginas: int,
        limite_bytes: int,
)  -> int:
    restantes = total_paginas - inicio
    if _tamano_del_rango(lector, inicio, restantes) <= limite_bytes:
        return restantes

    mejor, bajo, alto = 1, 1, restantes - 1
    while bajo <= alto:
        medio = (bajo + alto) // 2
        if _tamano_del_rango(lector, inicio, medio) <= limite_bytes:
            mejor, bajo = medio, medio + 1
        else: 
            alto = medio -1
    return mejor

def _tamano_del_rango(lector: PdfReader, inicio: int, cantidad: int) -> int:
    buffer = BytesIO()
    _crear_escritor(lector, inicio, cantidad).write(buffer)
    return buffer.tell()

def _guardar_rango(lector: PdfReader, inicio: int, cantidad: int, ruta: Path) -> None:
    with open(ruta, "wb") as archivo:
        _crear_escritor(lector, inicio, cantidad).write(archivo)

def _crear_escritor(lector: PdfReader, inicio: int, cantidad: int) -> PdfWriter:
    escritor = PdfWriter()
    for indice in range(inicio, inicio + cantidad):
        escritor.add_page(lector.pages[indice])
    return escritor

def _ruta_de_parte(ruta_pdf: Path, numero: int) -> Path:
    return ruta_pdf.with_name(f"{ruta_pdf.stem}_parte{numero:02d}{ruta_pdf.suffix}")
