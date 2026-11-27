
import curses

from utilidades import obtener_informacion

ALTO_MINIMO = 22
ANCHO_MINIMO = 50


def configurar_interfaz():
    """Configura los colores y el cursor."""
    curses.curs_set(0)
    curses.start_color()

    curses.init_pair(1, curses.COLOR_CYAN, curses.COLOR_BLACK)
    curses.init_pair(2, curses.COLOR_WHITE, curses.COLOR_BLACK)
    curses.init_pair(3, curses.COLOR_BLACK, curses.COLOR_CYAN)


def escribir_texto(ventana, fila, columna, texto, estilo=0):
    """Escribe texto respetando las dimensiones de la ventana."""
    alto, ancho = ventana.getmaxyx()

    if not 0 <= fila < alto:
        return

    if not 0 <= columna < ancho:
        return

    capacidad = ancho - columna - 1

    if capacidad <= 0:
        return

    texto = str(texto)

    texto = "".join(
        caracter if caracter.isprintable() else "?"
        for caracter in texto
    )

    try:
        ventana.addnstr(
            fila,
            columna,
            texto,
            capacidad,
            estilo,
        )

    except curses.error:
        pass


def dibujar_archivos(ventana, archivos, seleccion, activo):
    """Muestra los archivos y resalta el seleccionado."""
    alto, ancho = ventana.getmaxyx()

    capacidad = alto - 4
    inicio = max(0, seleccion - capacidad + 1)

    visibles = archivos[inicio:inicio + capacidad]

    for indice, archivo in enumerate(visibles, start=inicio):
        fila = indice - inicio + 3

        if archivo.is_dir():
            nombre = f"[DIR] {archivo.name}"
            color = curses.color_pair(1)

        else:
            nombre = archivo.name
            color = curses.color_pair(2)

        if activo and indice == seleccion:
            color = curses.color_pair(3)

        texto = nombre[:ancho - 4].ljust(ancho - 4)

        escribir_texto(
            ventana,
            fila,
            2,
            texto,
            color,
        )

    if not archivos:
        escribir_texto(
            ventana,
            3,
            2,
            "Carpeta vacia",
        )


def dibujar_panel(
    alto, ancho, fila, columna,
    titulo, activo, ruta, archivos, seleccion
):
    """Crea un panel y muestra su contenido."""
    ventana = curses.newwin(
        alto,
        ancho,
        fila,
        columna,
    )

    color = curses.color_pair(1 if activo else 2)

    ventana.attron(color)
    ventana.box()

    if activo:
        titulo = f"{titulo} [ACTIVO]"

    escribir_texto(
        ventana,
        0,
        2,
        titulo[:ancho - 4],
        curses.A_BOLD,
    )

    ventana.attroff(color)

    escribir_texto(
        ventana,
        1,
        2,
        str(ruta)[:ancho - 4],
    )

    dibujar_archivos(
        ventana,
        archivos,
        seleccion,
        activo,
    )

    ventana.noutrefresh()


def dibujar_propiedades(alto, ancho, fila, archivo):
    """Muestra las propiedades del archivo seleccionado."""
    ventana = curses.newwin(
        alto,
        ancho,
        fila,
        0,
    )

    ventana.box()

    escribir_texto(
        ventana,
        0,
        2,
        "PROPIEDADES DEL ARCHIVO",
        curses.color_pair(1) | curses.A_BOLD,
    )

    if archivo is None:
        escribir_texto(
            ventana,
            1,
            2,
            "No hay archivos disponibles",
        )

    else:
        try:
            datos = obtener_informacion(archivo)

            lineas = [
                f"Nombre: {datos['nombre']}",
                f"Tamano: {datos['tamano']}",
                f"Permisos: {datos['permisos']}",
                f"Propietario: {datos['propietario']}",
                f"Modificado: {datos['fecha']}",
            ]

            for fila_texto, texto in enumerate(
                lineas,
                start=1,
            ):
                escribir_texto(
                    ventana,
                    fila_texto,
                    2,
                    texto[:ancho - 4],
                )

        except OSError:
            escribir_texto(
                ventana,
                1,
                2,
                "No se pudieron obtener las propiedades",
            )

    ventana.noutrefresh()


def dibujar_menu(stdscr, mensaje):
    """Presenta los comandos en varias lineas."""
    alto, ancho = stdscr.getmaxyx()

    opciones = [
        "1: Config",
        "2: Renombrar",
        "3: Ver",
        "4: Buscar",
        "5: Copiar",
        "6: Mover",
        "7: Crear",
        "8: Eliminar",
        "9: Papelera",
        "P: Permisos",
        "T: Tamano",
        "F: Favoritos",
    ]

    columnas = 4 if ancho >= 66 else 3
    ancho_columna = (ancho - 4) // columnas

    for indice, opcion in enumerate(opciones):
        fila = alto - 7 + indice // columnas
        columna = 2 + (indice % columnas) * ancho_columna

        escribir_texto(
            stdscr,
            fila,
            columna,
            opcion,
            curses.color_pair(1),
        )

    escribir_texto(
        stdscr,
        alto - 3,
        2,
        "Flechas: Navegar | TAB: Panel | ENTER: Abrir",
    )

    escribir_texto(
        stdscr,
        alto - 2,
        2,
        "BACKSPACE: Regresar | Q: Salir",
    )

    escribir_texto(
        stdscr,
        alto - 1,
        2,
        mensaje or "Estado: Explorador listo.",
        curses.A_BOLD,
    )


def mostrar_paneles(
    stdscr, panel_activo, rutas,
    archivos, selecciones, mensaje=""
):
    """Organiza los paneles, propiedades y menu."""
    stdscr.erase()

    alto, ancho = stdscr.getmaxyx()

    if alto < ALTO_MINIMO or ancho < ANCHO_MINIMO:
        escribir_texto(
            stdscr,
            0,
            0,
            "Amplia la terminal",
        )

        escribir_texto(
            stdscr,
            1,
            0,
            "Minimo: 50 columnas y 22 filas",
        )

        escribir_texto(
            stdscr,
            2,
            0,
            "Q: Salir",
        )

        stdscr.refresh()
        return

    ancho_panel = ancho // 2
    alto_panel = alto - 16

    escribir_texto(
        stdscr,
        0,
        2,
        "EXPLORADOR DE ARCHIVOS - UTH | EQUIPO 7",
        curses.color_pair(1) | curses.A_BOLD,
    )

    dibujar_menu(stdscr, mensaje)

    stdscr.noutrefresh()

    dibujar_panel(
        alto_panel,
        ancho_panel,
        2,
        0,
        "Panel izquierdo",
        panel_activo == 0,
        rutas[0],
        archivos[0],
        selecciones[0],
    )

    dibujar_panel(
        alto_panel,
        ancho - ancho_panel,
        2,
        ancho_panel,
        "Panel derecho",
        panel_activo == 1,
        rutas[1],
        archivos[1],
        selecciones[1],
    )

    archivo = None

    if archivos[panel_activo]:
        archivo = archivos[panel_activo][
            selecciones[panel_activo]
        ]


    dibujar_propiedades(
        alto=7,
        ancho=ancho,
        fila=alto - 14,
        archivo=archivo,
    )

    curses.doupdate()
