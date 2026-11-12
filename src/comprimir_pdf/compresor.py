from pathlib import Path
from dataclasses import replace

from pypdf import PdfReader, PdfWriter
from pypdf.errors import PdfReadError

from .errores import ArchivoNoEncontrado, PdfInvalido, PdfProtegido
from .modelos import OpcionesCompresion, ResultadoCompresion
from .divisor import dividir_pdf


def comprimir_pdf(
    ruta_entrada: Path,
    ruta_salida: Path,
    opciones: OpcionesCompresion,
) -> ResultadoCompresion:
    _validar_existencia(ruta_entrada)
    lector = _abrir_pdf(ruta_entrada)

    escritor = _crear_escritor_optimizado(lector, opciones)
    if not _intentar_eliminar_duplicados(escritor):
        # El paso falló a medias y pudo dejar el escritor inconsistente:
        # se reconstruye desde cero, sin eliminar duplicados.
        escritor = _crear_escritor_optimizado(lector, opciones)

    _guardar(escritor, ruta_salida)
    resultado = _construir_resultado(ruta_entrada, ruta_salida)
    return _dividir_si_hace_falta(resultado, opciones)

def _dividir_si_hace_falta(
        resultado: ResultadoCompresion,
        opciones: OpcionesCompresion,
) -> ResultadoCompresion:
    limite = opciones.limite_parte_bytes
    if limite is None or resultado.bytes_comprimido <= limite:
        return resultado

    partes = dividir_pdf(resultado.ruta_comprimida, limite)
    resultado.ruta_comprimida.unlink() #Las partes reemplazan el archivo completo
    return replace(resultado, partes=tuple(partes))


def _validar_existencia(ruta: Path) -> None:
    if not ruta.is_file():
        raise ArchivoNoEncontrado("El archivo ya no existe.")


def _abrir_pdf(ruta: Path) -> PdfReader:
    try:
        lector = PdfReader(ruta)
    except PdfReadError as error:
        raise PdfInvalido("No es un PDF válido.") from error
    if lector.is_encrypted:
        raise PdfProtegido("Está protegido con contraseña.")
    return lector


def _crear_escritor_optimizado(
    lector: PdfReader,
    opciones: OpcionesCompresion,
) -> PdfWriter:
    escritor = _copiar_paginas(lector)
    _comprimir_contenido(escritor)
    if opciones.calidad_imagen is not None:
        _recomprimir_imagenes(escritor, opciones.calidad_imagen)
    return escritor


def _copiar_paginas(lector: PdfReader) -> PdfWriter:
    escritor = PdfWriter()
    for pagina in lector.pages:
        escritor.add_page(pagina)
    return escritor


def _comprimir_contenido(escritor: PdfWriter) -> None:
    for pagina in escritor.pages:
        pagina.compress_content_streams()


def _recomprimir_imagenes(escritor: PdfWriter, calidad: int) -> None:
    for pagina in escritor.pages:
        _recomprimir_imagenes_de_pagina(pagina, calidad)


def _recomprimir_imagenes_de_pagina(pagina, calidad: int) -> None:
    try:
        cantidad = len(pagina.images)
    except Exception:
        return  # no se pudieron leer las imágenes de esta página

    for indice in range(cantidad):
        _recomprimir_imagen(pagina, indice, calidad)


def _recomprimir_imagen(pagina, indice: int, calidad: int) -> None:
    try:
        imagen = pagina.images[indice]
        imagen.replace(imagen.image, quality=calidad)
    except Exception:
        # Formato no soportado (por ejemplo JBIG2), imagen dañada, etc.:
        # se deja intacta y se continúa con las demás.
        pass


def _intentar_eliminar_duplicados(escritor: PdfWriter) -> bool:
    """Devuelve True si el paso se completó; False si falló."""
    try:
        escritor.compress_identical_objects(
            remove_duplicates=True,
            remove_unreferenced=True,
        )
        return True
    except Exception:
        # Es una optimización opcional: por ejemplo, falla con imágenes
        # JBIG2 si no está instalado el programa jbig2dec.
        return False


def _guardar(escritor: PdfWriter, ruta: Path) -> None:
    with open(ruta, "wb") as archivo:
        escritor.write(archivo)


def _construir_resultado(entrada: Path, salida: Path) -> ResultadoCompresion:
    return ResultadoCompresion(
        ruta_original=entrada,
        ruta_comprimida=salida,
        bytes_original=entrada.stat().st_size,
        bytes_comprimido=salida.stat().st_size,
    )