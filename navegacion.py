
from pathlib import Path


def obtener_clave(elemento, criterio):
    """Obtiene el valor utilizado para ordenar."""
    if criterio == "nombre":
        return elemento.name.casefold()

    try:
        datos = elemento.stat()

        if criterio == "tamano":
            return datos.st_size

        if criterio == "fecha":
            return datos.st_mtime

    except OSError:
        return -1

    raise ValueError("Criterio de ordenamiento no valido.")


def ordenar_archivos(
    archivos, criterio="nombre", descendente=False
):
    """Ordena archivos manteniendo las carpetas primero."""
    if criterio not in ("nombre", "tamano", "fecha"):
        raise ValueError("Criterio de ordenamiento no valido.")

    carpetas = []
    documentos = []

    for elemento in archivos:
        if elemento.is_dir():
            carpetas.append(elemento)
        else:
            documentos.append(elemento)

    carpetas.sort(
        key=lambda elemento: (
            obtener_clave(elemento, criterio),
            elemento.name.casefold(),
        ),
        reverse=descendente,
    )

    documentos.sort(
        key=lambda elemento: (
            obtener_clave(elemento, criterio),
            elemento.name.casefold(),
        ),
        reverse=descendente,
    )

    return carpetas + documentos


def listar_archivos(
    ruta,
    mostrar_ocultos=False,
    criterio="nombre",
    descendente=False,
):
    """Obtiene y ordena los elementos de un directorio."""
    directorio = Path(ruta)
    archivos = []

    for elemento in directorio.iterdir():
        if (
            not mostrar_ocultos
            and elemento.name.startswith(".")
        ):
            continue

        archivos.append(elemento)

    return ordenar_archivos(
        archivos,
        criterio,
        descendente,
    )


def mover_seleccion(seleccion, direccion, total):
    """Mueve la seleccion sin superar los limites."""
    if total == 0:
        return 0

    nueva_posicion = seleccion + direccion

    return max(0, min(nueva_posicion, total - 1))


def entrar_directorio(elemento):
    """Devuelve la ruta si el elemento es un directorio."""
    elemento = Path(elemento)

    if elemento.is_dir():
        return elemento

    return None


def regresar_directorio(ruta):
    """Devuelve la ruta del directorio padre."""
    return Path(ruta).parent
