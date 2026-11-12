UNIDADES = ("B", "KB", "MB", "GB")
BASE = 1024

def tamano_legible(cantidad_bytes: float) -> str:
    for unidad in UNIDADES[:-1]:
        if cantidad_bytes < BASE:
            return f"{cantidad_bytes:.1f}{unidad}"
        cantidad_bytes /= BASE
    return f"{cantidad_bytes:.1f}{UNIDADES[-1]}"