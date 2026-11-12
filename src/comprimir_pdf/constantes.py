TITULO_APP = "PDF Utilities"
SUFIJO_SALIDA = "_comprimido"

PERFIL_POR_DEFECTO = "Equilibrado (recomendado)"

PERFILES_CALIDAD = {
    "Alta calidad": 80,
    PERFIL_POR_DEFECTO: 60,
    "Maxima compresion": 30,
    "Solo optimizar (sin tocar imagenes)": None,
}

BYTES_POR_MB = 1024 * 1024
LIMITE_PARTE_MB_POR_DEFECTO = 4