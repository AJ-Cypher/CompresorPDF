import traceback
from dataclasses import dataclass
from pathlib import Path
from queue import Empty, Queue
from threading import Thread

from ..compresor import comprimir_pdf
from ..errores import ErrorCompresion
from ..modelos import OpcionesCompresion, ResultadoCompresion
from ..rutas import ruta_salida_para


@dataclass(frozen=True)
class ArchivoProcesado:
    ruta_entrada: Path
    resultado: ResultadoCompresion | None = None
    mensaje_error: str | None = None


@dataclass(frozen=True)
class LoteTerminado:
    pass


class ControladorCompresion:
    def __init__(self) -> None:
        self._eventos: Queue = Queue()
        self._hilo: Thread | None = None

    @property
    def ocupado(self) -> bool:
        return self._hilo is not None and self._hilo.is_alive()

    def iniciar(
        self,
        rutas: list[Path],
        carpeta_destino: Path | None,
        opciones: OpcionesCompresion,
    ) -> None:
        if self.ocupado:
            return
        self._hilo = Thread(
            target=self._procesar_lote,
            args=(rutas, carpeta_destino, opciones),
            daemon=True,
        )
        self._hilo.start()

    def obtener_eventos(self) -> list:
        eventos = []
        while True:
            try:
                eventos.append(self._eventos.get_nowait())
            except Empty:
                return eventos

    def _procesar_lote(
        self,
        rutas: list[Path],
        carpeta_destino: Path | None,
        opciones: OpcionesCompresion,
    ) -> None:
        for ruta in rutas:
            self._eventos.put(self._procesar_archivo(ruta, carpeta_destino, opciones))
        self._eventos.put(LoteTerminado())

    @staticmethod
    def _procesar_archivo(
        ruta: Path,
        carpeta_destino: Path | None,
        opciones: OpcionesCompresion,
    ) -> ArchivoProcesado:
        try:
            salida = ruta_salida_para(ruta, carpeta_destino)
            resultado = comprimir_pdf(ruta, salida, opciones)
            return ArchivoProcesado(ruta, resultado=resultado)
        except ErrorCompresion as error:
            return ArchivoProcesado(ruta, mensaje_error=str(error))
        except Exception as error:
            traceback.print_exc()  # <-- muestra el error completo en el cmd
            return ArchivoProcesado(ruta, mensaje_error=f"Error inesperado: {error}")