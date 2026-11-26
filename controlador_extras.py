
from dialogos import confirmar_operacion, solicitar_texto
from permisos import (
    cambiar_permisos,
    obtener_permisos,
    validar_permisos,
)
from preferencias import actualizar_vistas
from tamano import calcular_tamano
from utilidades import formatear_tamano


def modificar_permisos(
    stdscr, panel, rutas, archivos, selecciones
):
    """Coordina el cambio de permisos desde la interfaz."""
    if not archivos[panel]:
        return "No hay archivos seleccionados."

    elemento = archivos[panel][selecciones[panel]]

    try:
        actuales = obtener_permisos(elemento)

        nuevos = solicitar_texto(
            stdscr,
            "CAMBIAR PERMISOS - UTH",
            f"{elemento.name} ({actuales}). Nuevos permisos:",
        )

        if nuevos is None:
            return "Operacion cancelada."

        nuevos = nuevos.strip()

        validar_permisos(nuevos)

        if nuevos == actuales:
            return "Los permisos no han cambiado."

        mensaje = (
            f"Cambiar permisos de {elemento.name}: "
            f"{actuales} -> {nuevos}?"
        )

        if not confirmar_operacion(stdscr, mensaje):
            return "Operacion cancelada."

        resultado = cambiar_permisos(elemento, nuevos)

    except (OSError, ValueError, TypeError) as error:
        return f"Error: {error}"

    try:
        actualizar_vistas(
            rutas,
            archivos,
            selecciones,
        )

    except OSError:
        return (
            "Permisos modificados. "
            "Error al actualizar paneles."
        )

    return f"Permisos modificados correctamente: {resultado}"


def consultar_tamano(
    stdscr, panel, archivos, selecciones
):
    """Calcula el tamano total del elemento seleccionado."""
    if not archivos[panel]:
        return "No hay archivos seleccionados."

    elemento = archivos[panel][selecciones[panel]]

    try:
        if elemento.is_dir():
            mensaje = (
                f"Calcular tamano total de "
                f"{elemento.name}?"
            )

            if not confirmar_operacion(stdscr, mensaje):
                return "Operacion cancelada."

        total = calcular_tamano(elemento)
        resultado = formatear_tamano(total)

    except (OSError, ValueError) as error:
        return f"Error: {error}"

    return (
        f"Tamano total: {resultado} "
        f"({total:,} bytes) - {elemento.name}"
    )
