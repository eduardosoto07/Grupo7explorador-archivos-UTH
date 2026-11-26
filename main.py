
import curses
from pathlib import Path

from controlador import (
    buscar_elemento,
    configurar_explorador,
    crear_directorio,
    eliminar_elemento,
    recuperar_elemento,
    renombrar_elemento,
    transferir_archivo,
    visualizar_elemento,
)
from controlador_extras import (
    consultar_tamano,
    modificar_permisos,
)
from interfaz import configurar_interfaz, mostrar_paneles
from navegacion import (
    entrar_directorio,
    mover_seleccion,
    regresar_directorio,
)
from preferencias import obtener_archivos
from vista_favoritos import seleccionar_favorito


def cambiar_ruta(rutas, archivos, selecciones, panel, nueva_ruta):
    """Actualiza la ruta respetando las preferencias."""
    if nueva_ruta is None:
        return

    nuevos_archivos = obtener_archivos(nueva_ruta)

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
        obtener_archivos(rutas[0]),
        obtener_archivos(rutas[1]),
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
            stdscr.move(alto - 2, 0)
            stdscr.clrtoeol()

            stdscr.addnstr(
                alto - 2,
                2,
                "Flechas: Mover | ENTER: Abrir | "
                "BACKSPACE: Regresar | TAB | Q: Salir",
                ancho - 3,
            )

            stdscr.move(alto - 1, 0)
            stdscr.clrtoeol()

            stdscr.addnstr(
                alto - 1,
                2,
                mensaje or (
                    "F: Favoritos | P: Permisos | T: Tamano | "
                    "1: Config | 2: Ren | 3: Ver | "
                    "4: Buscar | 5: Copiar | 6: Mover | "
                    "7: Crear | 8: Eliminar | 9: Papelera"
                ),
                ancho - 3,
            )

            stdscr.refresh()

        tecla = stdscr.getch()
        mensaje = ""

        # Salir del explorador.
        if tecla in (ord("q"), ord("Q")):
            break

        # Redimensionar la terminal.
        elif tecla == curses.KEY_RESIZE:
            continue

        # Cambiar de panel.
        elif tecla == 9:
            panel_activo = 1 - panel_activo

        # Subir seleccion.
        elif tecla == curses.KEY_UP:
            selecciones[panel_activo] = mover_seleccion(
                selecciones[panel_activo],
                -1,
                len(archivos[panel_activo]),
            )

        # Bajar seleccion.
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

        # Configurar el explorador.
        elif tecla == ord("1"):
            mensaje = configurar_explorador(
                stdscr,
                rutas,
                archivos,
                selecciones,
            )

        # Renombrar archivo o carpeta.
        elif tecla == ord("2"):
            mensaje = renombrar_elemento(
                stdscr,
                panel_activo,
                rutas,
                archivos,
                selecciones,
            )

        # Visualizar archivo de texto.
        elif tecla == ord("3"):
            mensaje = visualizar_elemento(
                stdscr,
                panel_activo,
                archivos,
                selecciones,
            )

        # Buscar archivos y carpetas.
        elif tecla == ord("4"):
            mensaje = buscar_elemento(
                stdscr,
                panel_activo,
                rutas,
                archivos,
                selecciones,
            )

        # Copiar archivo.
        elif tecla == ord("5"):
            mensaje = transferir_archivo(
                stdscr,
                panel_activo,
                rutas,
                archivos,
                selecciones,
            )

        # Mover archivo.
        elif tecla == ord("6"):
            mensaje = transferir_archivo(
                stdscr,
                panel_activo,
                rutas,
                archivos,
                selecciones,
                mover=True,
            )

        # Crear carpeta.
        elif tecla == ord("7"):
            mensaje = crear_directorio(
                stdscr,
                panel_activo,
                rutas,
                archivos,
                selecciones,
            )

        # Enviar a la papelera.
        elif tecla == ord("8"):
            mensaje = eliminar_elemento(
                stdscr,
                panel_activo,
                rutas,
                archivos,
                selecciones,
            )

        # Consultar y restaurar papelera.
        elif tecla == ord("9"):
            mensaje = recuperar_elemento(
                stdscr,
                rutas,
                archivos,
                selecciones,
            )

        # Cambiar permisos.
        elif tecla in (ord("p"), ord("P")):
            mensaje = modificar_permisos(
                stdscr,
                panel_activo,
                rutas,
                archivos,
                selecciones,
            )

        # Calcular tamano total.
        elif tecla in (ord("t"), ord("T")):
            mensaje = consultar_tamano(
                stdscr,
                panel_activo,
                archivos,
                selecciones,
            )

        # Administrar rutas favoritas.
        elif tecla in (ord("f"), ord("F")):
            try:
                nueva_ruta = seleccionar_favorito(
                    stdscr,
                    rutas[panel_activo],
                )

                if nueva_ruta is not None:
                    cambiar_ruta(
                        rutas,
                        archivos,
                        selecciones,
                        panel_activo,
                        nueva_ruta,
                    )

                    mensaje = (
                        f"Ruta favorita abierta: {nueva_ruta}"
                    )

            except (OSError, ValueError) as error:
                mensaje = f"Error: {error}"


if __name__ == "__main__":
    curses.wrapper(main)
