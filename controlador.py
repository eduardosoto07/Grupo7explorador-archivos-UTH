
from dialogos import confirmar_operacion
from navegacion import listar_archivos, mover_seleccion
from operaciones import copiar_archivo, mover_archivo


def actualizar_paneles(rutas, archivos, selecciones):
    """Actualiza el contenido de ambos paneles."""
    for panel in range(2):
        archivos[panel] = listar_archivos(rutas[panel])

        selecciones[panel] = mover_seleccion(
            selecciones[panel],
            0,
            len(archivos[panel])
        )


def transferir_archivo(
    stdscr, panel, rutas, archivos, selecciones, mover=False
):
    """Coordina las operaciones de copiar y mover."""
    if not archivos[panel]:
        return "No hay archivos seleccionados."

    origen = archivos[panel][selecciones[panel]]
    destino = rutas[1 - panel] / origen.name

    accion = "Mover" if mover else "Copiar"

    mensaje = f"{accion}: {origen} -> {destino}?"

    if not confirmar_operacion(stdscr, mensaje):
        return "Operacion cancelada."

    try:
        if mover:
            mover_archivo(origen, destino)
        else:
            copiar_archivo(origen, destino)

    except (OSError, ValueError) as error:
        return f"Error: {error}"

    try:
        actualizar_paneles(rutas, archivos, selecciones)
    except OSError:
        return "Operacion realizada. Error al actualizar paneles."

    return "Operacion realizada correctamente."
