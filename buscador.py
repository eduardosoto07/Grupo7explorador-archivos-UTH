
import os
from pathlib import Path

LIMITE_RESULTADOS = 500


def buscar_archivos(ruta, consulta, mostrar_ocultos=False):
    """Busca archivos y carpetas dentro de una ruta."""
    directorio = Path(ruta)
    consulta = consulta.strip().casefold()

    if not consulta:
        raise ValueError("Introduce un texto para buscar.")

    if not directorio.is_dir():
        raise ValueError("La ruta no es un directorio.")

    resultados = []

    for raiz, carpetas, archivos in os.walk(
        directorio, followlinks=False
    ):
        if not mostrar_ocultos:
            carpetas[:] = [
                nombre
                for nombre in carpetas
                if not nombre.startswith(".")
            ]

            archivos = [
                nombre
                for nombre in archivos
                if not nombre.startswith(".")
            ]

        carpetas.sort()
        archivos.sort()

        for nombre in carpetas + archivos:
            if consulta in nombre.casefold():
                resultados.append(Path(raiz) / nombre)

                if len(resultados) >= LIMITE_RESULTADOS:
                    return resultados

    return resultados
