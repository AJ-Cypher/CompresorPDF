from pathlib import Path

from .constantes import SUFIJO_SALIDA

def ruta_salida_para(entrada: Path, carpeta_destino: Path | None = None) -> Path:
    carpeta = carpeta_destino or entrada.parent
    nombre = f"{entrada.stem}{SUFIJO_SALIDA}{entrada.suffix}"
    return carpeta / nombre
