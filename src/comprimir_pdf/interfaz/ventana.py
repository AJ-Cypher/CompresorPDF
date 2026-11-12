import tkinter as tk
import sys
from pathlib import Path
from tkinter import filedialog, messagebox, ttk


from ..constantes import (
    BYTES_POR_MB,
    LIMITE_PARTE_MB_POR_DEFECTO,
    PERFIL_POR_DEFECTO,
    PERFILES_CALIDAD,
    TITULO_APP,
)
from ..formato import tamano_legible
from ..modelos import OpcionesCompresion, ResultadoCompresion
from .controlador import ArchivoProcesado, ControladorCompresion, LoteTerminado
from .tema import aplicar_tema

COLUMNAS = (
    ("archivo", "Archivo", 280),
    ("original", "Original", 90),
    ("comprimido", "Comprimido", 90),
    ("ahorro", "Ahorro", 70),
    ("estado", "Estado", 190),
)
TEXTO_MISMA_CARPETA = "Misma carpeta que el original"
SIN_DATO = "—"
INTERVALO_SONDEO_MS = 100


class VentanaPrincipal(tk.Tk):
    def __init__(self, controlador: ControladorCompresion) -> None:
        super().__init__()
        self._controlador = controlador
        self._carpeta_destino: Path | None = None

        self.title(TITULO_APP)
        self.geometry("780x520")
        self.minsize(680, 440)
        aplicar_tema(self)
        self._poner_icono()
        self._construir_interfaz()

    # ---------- Construcción de la interfaz ----------

    def _poner_icono(self) -> None:
        ruta = self._ruta_recurso("icono.ico")
        if ruta.is_file():
            self.iconbitmap(default=str(ruta))

    @staticmethod
    def _ruta_recurso(nombre: str) -> Path:
        base = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parents[3]))
        return base / nombre

    def _construir_interfaz(self) -> None:
        self._construir_barra_archivos()
        self._construir_pie()
        self._construir_opciones()
        self._construir_tabla()

    def _construir_barra_archivos(self) -> None:
        barra = ttk.Frame(self, padding=(10, 10, 10, 0))
        barra.pack(fill="x", side="top")
        ttk.Button(barra, text="Agregar PDFs…", command=self._agregar_archivos).pack(side="left")
        ttk.Button(barra, text="Quitar seleccionados", command=self._quitar_seleccionados).pack(side="left", padx=6)
        ttk.Button(barra, text="Limpiar lista", command=self._limpiar_lista).pack(side="left")

    def _construir_pie(self) -> None:
        pie = ttk.Frame(self, padding=10)
        pie.pack(fill="x", side="bottom")

        self._progreso = ttk.Progressbar(pie, mode="determinate")
        self._progreso.pack(side="left", fill="x", expand=True)

        self._boton_comprimir = ttk.Button(pie, text="Comprimir", command=self._comprimir)
        self._boton_comprimir.pack(side="left", padx=(10, 0))

    def _construir_opciones(self) -> None:
        marco = ttk.LabelFrame(self, text="Opciones", padding=10)
        marco.pack(fill="x", padx=10, side="bottom")

        self._construir_fila_compresion(marco)
        self._construir_fila_destino(marco)
        self._construir_fila_division(marco)

    def _construir_fila_compresion(self, marco: ttk.LabelFrame) -> None:
        ttk.Label(marco, text="Compresión:").grid(row=0, column=0, sticky="w")
        self._perfil = tk.StringVar(value=PERFIL_POR_DEFECTO)
        ttk.Combobox(
            marco,
            textvariable=self._perfil,
            values=list(PERFILES_CALIDAD),
            state="readonly",
            width=36,
        ).grid(row=0, column=1, sticky="w", padx=8)

    def _construir_fila_destino(self, marco: ttk.LabelFrame) -> None:
        ttk.Label(marco, text="Guardar en:").grid(row=1, column=0, sticky="w", pady=(8, 0))
        self._etiqueta_destino = ttk.Label(marco, text=TEXTO_MISMA_CARPETA)
        self._etiqueta_destino.grid(row=1, column=1, sticky="w", padx=8, pady=(8, 0))
        ttk.Button(marco, text="Elegir carpeta…", command=self._elegir_carpeta).grid(row=1, column=2, pady=(8, 0))
        ttk.Button(marco, text="Restablecer", command=self._usar_misma_carpeta).grid(row=1, column=3, padx=6, pady=(8, 0))

    def _construir_fila_division(self, marco: ttk.LabelFrame) -> None:
        self._dividir = tk.BooleanVar(value=False)
        self._limite_mb = tk.StringVar(value=str(LIMITE_PARTE_MB_POR_DEFECTO))

        fila = ttk.Frame(marco)
        fila.grid(row=2, column=0, columnspan=4, sticky="w", pady=(8, 0))

        ttk.Checkbutton(
            fila,
            text="Dividir en partes de máximo",
            variable=self._dividir,
            command=self._alternar_campo_limite,
        ).pack(side="left")

        self._campo_limite = ttk.Entry(fila, textvariable=self._limite_mb, width=6)
        self._campo_limite.pack(side="left", padx=6)
        self._campo_limite.state(["disabled"])

        ttk.Label(fila, text="MB").pack(side="left")

    def _construir_tabla(self) -> None:
        contenedor = ttk.Frame(self, padding=10)
        contenedor.pack(fill="both", expand=True)

        self._tabla = ttk.Treeview(
            contenedor,
            columns=[clave for clave, _, _ in COLUMNAS],
            show="headings",
            selectmode="extended",
        )
        for clave, titulo, ancho in COLUMNAS:
            self._tabla.heading(clave, text=titulo)
            self._tabla.column(clave, width=ancho, anchor="w")

        barra_scroll = ttk.Scrollbar(contenedor, orient="vertical", command=self._tabla.yview)
        self._tabla.configure(yscrollcommand=barra_scroll.set)
        self._tabla.pack(side="left", fill="both", expand=True)
        barra_scroll.pack(side="right", fill="y")

    # ---------- Gestión de la lista de archivos ----------

    def _agregar_archivos(self) -> None:
        rutas = filedialog.askopenfilenames(
            title="Selecciona uno o varios PDFs",
            filetypes=[("Archivos PDF", "*.pdf")],
        )
        for ruta in rutas:
            self._agregar_fila(Path(ruta))

    def _agregar_fila(self, ruta: Path) -> None:
        identificador = str(ruta)
        if self._tabla.exists(identificador):
            return
        self._tabla.insert(
            "", "end", iid=identificador,
            values=(ruta.name, tamano_legible(ruta.stat().st_size), SIN_DATO, SIN_DATO, "Pendiente"),
        )

    def _quitar_seleccionados(self) -> None:
        if self._controlador.ocupado:
            return
        for identificador in self._tabla.selection():
            self._tabla.delete(identificador)

    def _limpiar_lista(self) -> None:
        if self._controlador.ocupado:
            return
        self._tabla.delete(*self._tabla.get_children())

    # ---------- Opciones ----------

    def _elegir_carpeta(self) -> None:
        carpeta = filedialog.askdirectory(title="Carpeta de destino")
        if carpeta:
            self._carpeta_destino = Path(carpeta)
            self._etiqueta_destino.config(text=str(self._carpeta_destino))

    def _usar_misma_carpeta(self) -> None:
        self._carpeta_destino = None
        self._etiqueta_destino.config(text=TEXTO_MISMA_CARPETA)

    def _alternar_campo_limite(self) -> None:
        estado = ["!disabled"] if self._dividir.get() else ["disabled"]
        self._campo_limite.state(estado)

    def _leer_opciones(self) -> OpcionesCompresion | None:
        calidad = PERFILES_CALIDAD[self._perfil.get()]
        if not self._dividir.get():
            return OpcionesCompresion(calidad_imagen=calidad)

        try:
            limite_mb = float(self._limite_mb.get().replace(",", "."))
            return OpcionesCompresion(
                calidad_imagen=calidad,
                limite_parte_bytes=int(limite_mb * BYTES_POR_MB),
            )
        except ValueError:
            messagebox.showerror(
                TITULO_APP,
                "Escribe un tamaño máximo válido en MB (mayor que 0).",
            )
            return None

    # ---------- Compresión ----------

    def _comprimir(self) -> None:
        rutas = [Path(identificador) for identificador in self._tabla.get_children()]
        if not rutas:
            messagebox.showinfo(TITULO_APP, "Agrega al menos un PDF para comprimir.")
            return

        opciones = self._leer_opciones()
        if opciones is None:
            return

        self._preparar_para_procesar(len(rutas))
        self._controlador.iniciar(rutas, self._carpeta_destino, opciones)
        self._sondear_eventos()

    def _preparar_para_procesar(self, cantidad_archivos: int) -> None:
        self._progreso.configure(maximum=cantidad_archivos, value=0)
        self._boton_comprimir.state(["disabled"])
        for identificador in self._tabla.get_children():
            self._tabla.set(identificador, "estado", "En cola…")

    def _sondear_eventos(self) -> None:
        for evento in self._controlador.obtener_eventos():
            if isinstance(evento, LoteTerminado):
                self._finalizar_lote()
                return
            self._mostrar_resultado(evento)
        self.after(INTERVALO_SONDEO_MS, self._sondear_eventos)

    def _mostrar_resultado(self, evento: ArchivoProcesado) -> None:
        identificador = str(evento.ruta_entrada)
        if not self._tabla.exists(identificador):
            return

        if evento.resultado is None:
            self._tabla.set(identificador, "comprimido", SIN_DATO)
            self._tabla.set(identificador, "ahorro", SIN_DATO)
            self._tabla.set(identificador, "estado", f"Error: {evento.mensaje_error}")
        else:
            resultado = evento.resultado
            self._tabla.set(identificador, "comprimido", tamano_legible(resultado.bytes_comprimido))
            self._tabla.set(identificador, "ahorro", f"{resultado.porcentaje_ahorro:.1f}%")
            self._tabla.set(identificador, "estado", self._describir_estado(resultado))

        self._progreso.step(1)

    @staticmethod
    def _describir_estado(resultado: ResultadoCompresion) -> str:
        if resultado.se_dividio:
            return f"Listo ({len(resultado.partes)} partes)"
        return "Listo" if resultado.se_redujo else "Sin reducción"

    def _finalizar_lote(self) -> None:
        self._boton_comprimir.state(["!disabled"])
        messagebox.showinfo(TITULO_APP, "Proceso terminado.")