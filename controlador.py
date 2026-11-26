
from buscador import buscar_archivos
from configuracion import mostrar_configuracion
from dialogos import confirmar_operacion, solicitar_texto
from operaciones import (
    copiar_archivo,
    crear_carpeta,
    mover_archivo,
    renombrar_archivo,
)
from papelera import enviar_papelera, restaurar_archivo
from preferencias import (
    actualizar_vistas,
    config,
    guardar_preferencias,
    obtener_archivos,
)
from visor import mostrar_visor
from vista_buscador import seleccionar_resultado
from vista_papelera import seleccionar_papelera


def actualizar_paneles(rutas, archivos, selecciones):
    """Actualiza ambos paneles aplicando las preferencias."""
    actualizar_vistas(rutas, archivos, selecciones)


def configurar_explorador(
    stdscr, rutas, archivos, selecciones
):
    """Modifica y guarda las preferencias de visualizacion."""
    anteriores = (
        config.criterio,
        config.descendente,
        config.mostrar_ocultos,
    )

    archivos_anteriores = archivos[:]
    selecciones_anteriores = selecciones[:]

    mostrar_configuracion(stdscr, config)

    try:
        actualizar_paneles(
            rutas,
            archivos,
            selecciones,
        )

        guardar_preferencias()

    except (OSError, ValueError, TypeError) as error:
        (
            config.criterio,
            config.descendente,
            config.mostrar_ocultos,
        ) = anteriores

        archivos[:] = archivos_anteriores
        selecciones[:] = selecciones_anteriores

        return f"Error al guardar configuracion: {error}"

    return "Configuracion aplicada y guardada correctamente."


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
            ruta_real = origen.resolve()

            for ruta in rutas:
                if ruta.resolve().is_relative_to(ruta_real):
                    return "No puedes mover una carpeta en uso."

            mover_archivo(origen, destino)

        else:
            copiar_archivo(origen, destino)

    except (OSError, ValueError, RuntimeError) as error:
        return f"Error: {error}"

    try:
        actualizar_paneles(rutas, archivos, selecciones)

    except OSError:
        return "Operacion realizada. Error al actualizar paneles."

    return "Operacion realizada correctamente."


def validar_nombre(nombre):
    """Comprueba que el nombre sea valido."""
    if not nombre or nombre in (".", ".."):
        raise ValueError("Nombre no valido.")

    if "/" in nombre or "\x00" in nombre:
        raise ValueError("Introduce solamente un nombre.")

    if len(nombre.encode("utf-8")) > 255:
        raise ValueError("El nombre es demasiado largo.")

    return nombre


def renombrar_elemento(
    stdscr, panel, rutas, archivos, selecciones
):
    """Coordina el cambio de nombre de un elemento."""
    if not archivos[panel]:
        return "No hay archivos seleccionados."

    origen = archivos[panel][selecciones[panel]]

    nuevo_nombre = solicitar_texto(
        stdscr,
        "RENOMBRAR ARCHIVO",
        f"Nuevo nombre para: {origen.name}",
    )

    if nuevo_nombre is None:
        return "Operacion cancelada."

    try:
        validar_nombre(nuevo_nombre)

        if nuevo_nombre == origen.name:
            return "El nombre no ha cambiado."

        ruta_real = origen.resolve()

        for ruta in rutas:
            if ruta.resolve().is_relative_to(ruta_real):
                return "No puedes renombrar una carpeta en uso."

        destino = origen.with_name(nuevo_nombre)

        if not confirmar_operacion(
            stdscr, f"Renombrar: {origen} -> {destino}?"
        ):
            return "Operacion cancelada."

        renombrar_archivo(origen, nuevo_nombre)

    except (OSError, ValueError, RuntimeError) as error:
        return f"Error: {error}"

    try:
        actualizar_paneles(rutas, archivos, selecciones)

        if destino in archivos[panel]:
            selecciones[panel] = archivos[panel].index(destino)

    except OSError:
        return "Archivo renombrado. Error al actualizar paneles."

    return "Archivo renombrado correctamente."


def crear_directorio(
    stdscr, panel, rutas, archivos, selecciones
):
    """Coordina la creacion de una carpeta."""
    nombre = solicitar_texto(
        stdscr,
        "CREAR CARPETA",
        "Introduce el nombre de la carpeta:",
    )

    if nombre is None:
        return "Operacion cancelada."

    try:
        validar_nombre(nombre)
        destino = rutas[panel] / nombre

        if not confirmar_operacion(
            stdscr, f"Crear carpeta: {destino}?"
        ):
            return "Operacion cancelada."

        crear_carpeta(destino)

    except (OSError, ValueError) as error:
        return f"Error: {error}"

    try:
        actualizar_paneles(rutas, archivos, selecciones)

        if destino in archivos[panel]:
            selecciones[panel] = archivos[panel].index(destino)

    except OSError:
        return "Carpeta creada. Error al actualizar paneles."

    return "Carpeta creada correctamente."


def eliminar_elemento(
    stdscr, panel, rutas, archivos, selecciones
):
    """Envia el elemento seleccionado a la papelera."""
    if not archivos[panel]:
        return "No hay archivos seleccionados."

    origen = archivos[panel][selecciones[panel]]

    try:
        ruta_real = origen.resolve()

        for ruta in rutas:
            if ruta.resolve().is_relative_to(ruta_real):
                return "No puedes eliminar una carpeta en uso."

        mensaje = f"Enviar a la papelera: {origen}?"

        if not confirmar_operacion(stdscr, mensaje):
            return "Operacion cancelada."

        enviar_papelera(origen)

    except (OSError, ValueError, RuntimeError) as error:
        return f"Error: {error}"

    try:
        actualizar_paneles(rutas, archivos, selecciones)

    except OSError:
        return "Elemento eliminado. Error al actualizar paneles."

    return "Elemento enviado a la papelera correctamente."


def recuperar_elemento(
    stdscr, rutas, archivos, selecciones
):
    """Selecciona y restaura un elemento de la papelera."""
    try:
        elemento = seleccionar_papelera(stdscr)

        if elemento is None:
            return "Operacion cancelada."

        nombre = elemento["nombre"]
        destino = elemento["ruta_original"]

        mensaje = f"Restaurar {nombre} en {destino}?"

        if not confirmar_operacion(stdscr, mensaje):
            return "Operacion cancelada."

        restaurar_archivo(elemento["identificador"])

    except (OSError, ValueError, KeyError) as error:
        return f"Error: {error}"

    try:
        actualizar_paneles(rutas, archivos, selecciones)

    except OSError:
        return "Elemento restaurado. Error al actualizar paneles."

    return "Elemento restaurado correctamente."


def visualizar_elemento(
    stdscr, panel, archivos, selecciones
):
    """Abre el elemento seleccionado en el visor."""
    if not archivos[panel]:
        return "No hay archivos seleccionados."

    archivo = archivos[panel][selecciones[panel]]

    try:
        if not archivo.is_file():
            return "Selecciona un archivo de texto."

        mostrar_visor(stdscr, archivo)

    except (OSError, ValueError) as error:
        return f"Error: {error}"

    return "Visor cerrado correctamente."


def buscar_elemento(
    stdscr, panel, rutas, archivos, selecciones
):
    """Busca elementos aplicando las preferencias actuales."""
    consulta = solicitar_texto(
        stdscr,
        "BUSCAR ARCHIVOS",
        "Introduce un nombre o extension:",
    )

    if consulta is None:
        return "Busqueda cancelada."

    if not consulta.strip():
        return "Introduce un texto para buscar."

    try:
        ruta_busqueda = rutas[panel]

        resultados = buscar_archivos(
            ruta_busqueda,
            consulta,
            mostrar_ocultos=config.mostrar_ocultos,
        )

        if not resultados:
            return "No se encontraron coincidencias."

        elemento = seleccionar_resultado(
            stdscr,
            ruta_busqueda,
            consulta,
            resultados,
        )

        if elemento is None:
            return "Busqueda cancelada."

        nueva_ruta = elemento.parent
        nuevos_archivos = obtener_archivos(nueva_ruta)

        if elemento not in nuevos_archivos:
            return "El elemento ya no esta disponible."

        nueva_seleccion = nuevos_archivos.index(elemento)

        rutas[panel] = nueva_ruta
        archivos[panel] = nuevos_archivos
        selecciones[panel] = nueva_seleccion

    except (OSError, ValueError) as error:
        return f"Error: {error}"

    return f"Elemento encontrado: {elemento.name}"
