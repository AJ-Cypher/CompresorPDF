class ErrorCompresion(Exception):
    """Error base de la aplicacion."""

class ArchivoNoEncontrado(ErrorCompresion):
    pass

class PdfProtegido(ErrorCompresion):
    pass

class PdfInvalido(ErrorCompresion):
    pass