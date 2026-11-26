
from configuracion import (
    cargar_configuracion,
    guardar_configuracion,
)
from navegacion import listar_archivos, mover_seleccion

config = cargar_configuracion()


def guardar_preferencias():
    """Almacena las preferencias actuales."""
    return guardar_configuracion(config)


def obtener_archivos(ruta):
    """Lista archivos aplicando las preferencias actuales."""
    return listar_archivos(
        ruta,
        mostrar_ocultos=config.mostrar_ocultos,
        criterio=config.criterio,
        descendente=config.descendente,
    )


def actualizar_vistas(rutas, archivos, selecciones):
    """Actualiza ambos paneles conservando la seleccion."""
    nuevas_listas = []
    nuevas_selecciones = []

    for panel in range(2):
        seleccionado = None

        if archivos[panel]:
            seleccionado = archivos[panel][selecciones[panel]]

        elementos = obtener_archivos(rutas[panel])

        if seleccionado in elementos:
            posicion = elementos.index(seleccionado)

        else:
            posicion = mover_seleccion(
                selecciones[panel],
                0,
                len(elementos),
            )

        nuevas_listas.append(elementos)
        nuevas_selecciones.append(posicion)

    archivos[:] = nuevas_listas
    selecciones[:] = nuevas_selecciones
