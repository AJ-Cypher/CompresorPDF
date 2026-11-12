from tkinter import Tk, ttk

NEGRO = "#221F1D"
NEGRO_SUAVE = "#2D2A28"
NEGRO_ELEVADO = "#3A3633"
TEXTO = "#F2EFEA"
TEXTO_APAGADO = "#8F8A84"
AMARILLO = "#FDDC01"
AMARILLO_HOVER = "#FFE84D"
AMARILLO_PRESIONADO = "#D9BC00"
TEXTO_SOBRE_AMARILLO = NEGRO

FUENTE = ("Segoe UI", 10)
FUENTE_NEGRITA = ("Segoe UI", 10, "bold")

def aplicar_tema(ventana: Tk) -> None:
    estilo = ttk.Style(ventana)
    estilo.theme_use("clam")
    ventana.configure(background=NEGRO)

    _configurar_base(estilo)
    _configurar_botones(estilo)
    _configurar_campos(estilo)
    _configurar_tabla(estilo)
    _configurar_progreso_y_scroll(estilo)
    _configurar_lista_desplegable(ventana)


def _configurar_base(estilo: ttk.Style) -> None:
    estilo.configure(
        ".",
        background=NEGRO,
        foreground=TEXTO,
        fieldbackground=NEGRO_SUAVE,
        bordercolor=NEGRO_ELEVADO,
        lightcolor=NEGRO,
        darkcolor=NEGRO,
        troughcolor=NEGRO_SUAVE,
        font=FUENTE,
    )
    estilo.configure("TLableframe", background=NEGRO, bordercolor=NEGRO_ELEVADO)
    estilo.configure("TLableframe.Lable", background=NEGRO, foreground=AMARILLO, font=FUENTE_NEGRITA)

def _configurar_botones(estilo: ttk.Style) -> None:
    estilo.configure(
        "TButton",
        background=AMARILLO,
        foreground=TEXTO_SOBRE_AMARILLO,
        bordercolor=AMARILLO,
        focuscolor=AMARILLO,
        padding=(12, 6),
        font=FUENTE_NEGRITA,
    )
    estilo.map(
        "TButton",
        background=[("disabled", NEGRO_ELEVADO),("pressed",AMARILLO_PRESIONADO), ("active", AMARILLO_HOVER)],
        foreground=[("disabled", TEXTO_APAGADO)],
        bordercolor=[("disabled", NEGRO_ELEVADO)],
    )

    estilo.configure("TCheckbutton", background=NEGRO, foreground=TEXTO, focuscolor=NEGRO)
    estilo.map(
        "TCheckbutton",
        background=[("active", NEGRO)],
        foreground=[("active", AMARILLO)],
        indicatorcolor=[("selected", AMARILLO), ("!selected", NEGRO_SUAVE)],
    )

def _configurar_campos(estilo: ttk.Style) -> None:
    estilo.configure(
        "TEntry",
        fieldbackground=NEGRO_SUAVE,
        foreground=TEXTO,
        insertcolor=AMARILLO,
        bordercolor=NEGRO_ELEVADO,
    )
    estilo.map(
        "TEntry",
        bordercolor=[("focus", AMARILLO)],
        fieldbackground=[("disabled", NEGRO)],
        foreground=[("disabled", TEXTO_APAGADO)],
    )

    estilo.configure(
        "TCombobox",
        fieldbackground=NEGRO_SUAVE,
        background=NEGRO_ELEVADO,
        foreground=TEXTO,
        arrowcolor=AMARILLO,
        bordercolor=NEGRO_ELEVADO,
    )
    estilo.map(
        "TCombobox",
        fieldbackground=[("readonly", NEGRO_SUAVE)],
        foreground=[("readonly", TEXTO)],
        selectbackground=[("readonly", NEGRO_SUAVE)],
        selectforeground=[("readonly", TEXTO)],
        bordercolor=[("focus", AMARILLO)],
    )

def _configurar_tabla(estilo: ttk.Style) -> None:
    estilo.configure(
        "Treeview",
        background=NEGRO_SUAVE,
        fieldbackground=NEGRO_SUAVE,
        foreground=TEXTO,
        bordercolor=NEGRO_ELEVADO,
        rowheight=28,
    )
    estilo.map(
        "Treeview",
        background=[("selected", AMARILLO)],
        foreground=[("selected", TEXTO_SOBRE_AMARILLO)],
    )
    estilo.configure(
        "Treeview.Heading",
        background=NEGRO_ELEVADO,
        foreground=AMARILLO,
        relief="flat",
        font=FUENTE_NEGRITA,
    )
    estilo.map("Treeview.Heading", background=[("active", NEGRO_ELEVADO)])

def _configurar_progreso_y_scroll(estilo: ttk.Style) -> None:
    estilo.configure(
        "Horizontal.TProgressbar",
        background=AMARILLO,
        troughcolor=NEGRO_SUAVE,
        bordercolor=NEGRO_ELEVADO,
        lightcolor=AMARILLO,
        darkcolor=AMARILLO,
    )
    estilo.configure(
        "Vertical.TScrollbar",
        background=NEGRO_ELEVADO,
        troughcolor=NEGRO,
        bordercolor=NEGRO,
        arrowcolor=AMARILLO,
    )
    estilo.map("Vertical.TScrollbar", background=[("active", AMARILLO)])

def _configurar_lista_desplegable(ventana: Tk) -> None:
    ventana.option_add("*TCombobox*Listbox.background", NEGRO_SUAVE)
    ventana.option_add("*TCombobox*Listbox.foreground", TEXTO)
    ventana.option_add("*TCombobox*Listbox.selectBackground", AMARILLO)
    ventana.option_add("*TCombobox*Listbox.selectForeground", TEXTO_SOBRE_AMARILLO)
