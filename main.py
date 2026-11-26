
import curses
from pathlib import Path

from controlador import (
    crear_directorio,
    renombrar_elemento,
    transferir_archivo,
)
from interfaz import configurar_interfaz, mostrar_paneles
from navegacion import (
    entrar_directorio,
    listar_archivos,
    mover_seleccion,
    regresar_directorio,
)


def cambiar_ruta(rutas, archivos, selecciones, panel, nueva_ruta):
    """Actualiza la ruta y el contenido de un panel."""
    if nueva_ruta is None:
        return

    nuevos_archivos = listar_archivos(nueva_ruta)

    rutas[panel] = nueva_ruta
    archivos[panel] = nuevos_archivos
    selecciones[panel] = 0


def main(stdscr):
    """Controla la ejecucion principal del explorador."""
    configurar_interfaz()
    stdscr.keypad(True)

    panel_activo = 0

    rutas = [
        Path.home(),
        Path.cwd(),
    ]

    archivos = [
        listar_archivos(rutas[0]),
        listar_archivos(rutas[1]),
    ]

    selecciones = [0, 0]
    mensaje = ""

    while True:
        mostrar_paneles(
            stdscr,
            panel_activo,
            rutas,
            archivos,
            selecciones,
        )

        alto, ancho = stdscr.getmaxyx()

        if alto >= 18 and ancho >= 50:
            stdscr.addnstr(
                alto - 1,
                2,
                mensaje or (
                    "2: Renombrar | 5: Copiar | "
                    "6: Mover | 7: Crear carpeta"
                ),
                ancho - 3,
            )
            stdscr.refresh()

        tecla = stdscr.getch()
        mensaje = ""

        # Salir del explorador.
        if tecla in (ord("q"), ord("Q")):
            break

        # Cambiar de panel.
        elif tecla == 9:
            panel_activo = 1 - panel_activo

        # Mover seleccion hacia arriba.
        elif tecla == curses.KEY_UP:
            selecciones[panel_activo] = mover_seleccion(
                selecciones[panel_activo],
                -1,
                len(archivos[panel_activo]),
            )

        # Mover seleccion hacia abajo.
        elif tecla == curses.KEY_DOWN:
            selecciones[panel_activo] = mover_seleccion(
                selecciones[panel_activo],
                1,
                len(archivos[panel_activo]),
            )

        # Entrar a un directorio.
        elif tecla in (10, 13, curses.KEY_ENTER):
            if archivos[panel_activo]:
                elemento = archivos[panel_activo][
                    selecciones[panel_activo]
                ]

                try:
                    nueva_ruta = entrar_directorio(elemento)

                    if nueva_ruta is None:
                        mensaje = "Selecciona una carpeta."
                    else:
                        cambiar_ruta(
                            rutas,
                            archivos,
                            selecciones,
                            panel_activo,
                            nueva_ruta,
                        )

                except OSError as error:
                    mensaje = f"Error de acceso: {error}"

        # Regresar al directorio anterior.
        elif tecla in (curses.KEY_BACKSPACE, 127, 8):
            try:
                nueva_ruta = regresar_directorio(
                    rutas[panel_activo]
                )

                cambiar_ruta(
                    rutas,
                    archivos,
                    selecciones,
                    panel_activo,
                    nueva_ruta,
                )

            except OSError as error:
                mensaje = f"Error de acceso: {error}"

        # Renombrar archivo o carpeta.
        elif tecla == ord("2"):
            mensaje = renombrar_elemento(
                stdscr,
                panel_activo,
                rutas,
                archivos,
                selecciones,
            )

        # Copiar archivo al panel contrario.
        elif tecla == ord("5"):
            mensaje = transferir_archivo(
                stdscr,
                panel_activo,
                rutas,
                archivos,
                selecciones,
            )

        # Mover archivo al panel contrario.
        elif tecla == ord("6"):
            mensaje = transferir_archivo(
                stdscr,
                panel_activo,
                rutas,
                archivos,
                selecciones,
                mover=True,
            )

        # Crear una carpeta en el panel activo.
        elif tecla == ord("7"):
            mensaje = crear_directorio(
                stdscr,
                panel_activo,
                rutas,
                archivos,
                selecciones,
            )


if __name__ == "__main__":
    curses.wrapper(main)
