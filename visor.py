
import curses
import stat
from pathlib import Path

LIMITE_BYTES = 1024 * 1024


def leer_archivo(ruta):
    """Lee un archivo de texto de forma segura."""
    archivo = Path(ruta)

    if not stat.S_ISREG(archivo.stat().st_mode):
        raise ValueError("Selecciona un archivo regular.")

    with archivo.open("rb") as contenido:
        datos = contenido.read(LIMITE_BYTES + 1)

    if len(datos) > LIMITE_BYTES:
        raise ValueError("El archivo supera el limite de 1 MB.")

    if b"\x00" in datos:
        raise ValueError("No se permiten archivos binarios.")

    try:
        texto = datos.decode("utf-8")

    except UnicodeDecodeError as error:
        raise ValueError(
            "El archivo no contiene texto UTF-8 valido."
        ) from error

    if any(
        not caracter.isprintable()
        and caracter not in "\n\r\t"
        for caracter in texto
    ):
        raise ValueError(
            "El archivo contiene caracteres no validos."
        )

    return texto.expandtabs(4).splitlines()


def dibujar_visor(stdscr, ruta, lineas, posicion):
    """Presenta el contenido del archivo seleccionado."""
    stdscr.erase()

    alto, ancho = stdscr.getmaxyx()

    if alto < 10 or ancho < 40:
        if ancho > 1:
            stdscr.addnstr(
                0, 0, "Amplia la terminal", ancho - 1
            )

        stdscr.refresh()
        return

    stdscr.addnstr(
        0, 2,
        "VISOR DE ARCHIVOS - UTH",
        ancho - 3,
        curses.A_BOLD,
    )

    stdscr.addnstr(
        2, 2,
        f"Archivo: {ruta.name}",
        ancho - 3,
    )

    stdscr.addnstr(
        3, 2,
        "Modo de solo lectura",
        ancho - 3,
    )

    capacidad = alto - 8

    visibles = lineas[posicion:posicion + capacidad]

    for indice, linea in enumerate(visibles, start=posicion):
        fila = indice - posicion + 4

        texto = f"{indice + 1:4} | {linea}"

        stdscr.addnstr(
            fila, 2, texto, ancho - 3
        )

    if lineas:
        estado = (
            f"Lineas: {posicion + 1}-"
            f"{min(posicion + capacidad, len(lineas))}"
            f" de {len(lineas)}"
        )

    else:
        estado = "Archivo vacio."

    stdscr.addnstr(
        alto - 4, 2,
        estado,
        ancho - 3,
    )

    stdscr.addnstr(
        alto - 3, 2,
        "1: Pag. anterior | 2: Pag. siguiente",
        ancho - 3,
    )

    stdscr.addnstr(
        alto - 2, 2,
        "3: Inicio | 4: Fin",
        ancho - 3,
    )

    stdscr.addnstr(
        alto - 1, 2,
        "Flechas: Mover | ESC: Regresar",
        ancho - 3,
    )

    stdscr.refresh()


def mostrar_visor(stdscr, ruta):
    """Controla la visualizacion y el desplazamiento."""
    ruta = Path(ruta)
    lineas = leer_archivo(ruta)

    posicion = 0

    stdscr.keypad(True)

    while True:
        alto, _ = stdscr.getmaxyx()

        capacidad = max(1, alto - 8)
        limite = max(0, len(lineas) - capacidad)

        posicion = max(0, min(posicion, limite))

        dibujar_visor(
            stdscr,
            ruta,
            lineas,
            posicion,
        )

        tecla = stdscr.getch()

        # Regresar al explorador.
        if tecla in (27, ord("q"), ord("Q")):
            return

        # Subir una linea.
        if tecla == curses.KEY_UP:
            posicion -= 1

        # Bajar una linea.
        elif tecla == curses.KEY_DOWN:
            posicion += 1

        # Retroceder una pagina.
        elif tecla in (ord("1"), curses.KEY_PPAGE):
            posicion -= capacidad

        # Avanzar una pagina.
        elif tecla in (ord("2"), curses.KEY_NPAGE):
            posicion += capacidad

        # Ir al principio del archivo.
        elif tecla in (ord("3"), curses.KEY_HOME):
            posicion = 0

        # Ir al final del archivo.
        elif tecla in (ord("4"), curses.KEY_END):
            posicion = limite
