import sys
from pathlib import Path

from PIL import Image

TAMANOS_ICO = [(16, 16), (24, 24), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)]
RUTA_SALIDA_POR_DEFECTO = Path("icono.ico")


def convertir_a_ico(ruta_imagen: Path, ruta_salida: Path = RUTA_SALIDA_POR_DEFECTO) -> None:
    imagen = Image.open(ruta_imagen).convert("RGBA")
    _hacer_cuadrada(imagen).save(ruta_salida, format="ICO", sizes=TAMANOS_ICO)


def _hacer_cuadrada(imagen: Image.Image) -> Image.Image:
    lado = max(imagen.size)
    lienzo = Image.new("RGBA", (lado, lado), (0, 0, 0, 0))
    posicion = ((lado - imagen.width) // 2, (lado - imagen.height) // 2)
    lienzo.paste(imagen, posicion)
    return lienzo

def main() -> None:
    if len(sys.argv) < 2:
        sys.exit("Uso: python convertir_icono.py logo.png")

    ruta_imagen = Path(sys.argv[1])
    if not ruta_imagen.is_file():
        sys.exit(f"No existe el archivo: {ruta_imagen}")

    convertir_a_ico(ruta_imagen)
    print(f"Icono creado: {RUTA_SALIDA_POR_DEFECTO}")


if __name__ == "__main__":
    main()