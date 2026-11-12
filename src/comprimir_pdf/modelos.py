from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class OpcionesCompresion:
    calidad_imagen: int | None = 60  
    limite_parte_bytes: int | None = None  

    def __post_init__(self):
        if self.calidad_imagen is not None and not 1 <= self.calidad_imagen <= 100:
            raise ValueError("La calidad debe estar entre 1 y 100.")
        if self.limite_parte_bytes is not None and self.limite_parte_bytes <= 0:
            raise ValueError("El límite por parte debe ser mayor que 0.")


@dataclass(frozen=True)
class ResultadoCompresion:
    ruta_original: Path
    ruta_comprimida: Path
    bytes_original: int
    bytes_comprimido: int 
    partes: tuple[Path, ...] = ()

    @property
    def porcentaje_ahorro(self) -> float:
        return (1 - self.bytes_comprimido / self.bytes_original) * 100

    @property
    def se_redujo(self) -> bool:
        return self.bytes_comprimido < self.bytes_original

    @property
    def se_dividio(self) -> bool:
        return len(self.partes) > 1