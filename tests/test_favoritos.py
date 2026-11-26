
import stat

import pytest

from favoritos import (
    agregar_favorito,
    cargar_favoritos,
    eliminar_favorito,
    guardar_favoritos,
)


def test_favoritos_predeterminados(tmp_path):
    """Comprueba el estado inicial sin favoritos."""
    registro = tmp_path / "favoritos.json"

    assert cargar_favoritos(registro) == []


def test_agregar_favorito(tmp_path):
    """Comprueba el almacenamiento de un directorio."""
    registro = tmp_path / "favoritos.json"

    carpeta = tmp_path / "Documentos"
    carpeta.mkdir()

    assert agregar_favorito(carpeta, registro) is True

    assert cargar_favoritos(registro) == [
        str(carpeta.resolve())
    ]


def test_rechazar_favorito_duplicado(tmp_path):
    """Impide almacenar rutas duplicadas."""
    registro = tmp_path / "favoritos.json"

    carpeta = tmp_path / "Documentos"
    carpeta.mkdir()

    agregar_favorito(carpeta, registro)

    assert agregar_favorito(carpeta, registro) is False
    assert len(cargar_favoritos(registro)) == 1


def test_eliminar_favorito(tmp_path):
    """Elimina el marcador sin borrar el directorio."""
    registro = tmp_path / "favoritos.json"

    carpeta = tmp_path / "Documentos"
    carpeta.mkdir()

    archivo = carpeta / "documento.txt"
    archivo.write_text("Contenido protegido")

    agregar_favorito(carpeta, registro)

    assert eliminar_favorito(carpeta, registro) is True
    assert cargar_favoritos(registro) == []
    assert carpeta.exists()
    assert archivo.read_text() == "Contenido protegido"


def test_rechazar_directorio_inexistente(tmp_path):
    """Impide guardar directorios inexistentes."""
    registro = tmp_path / "favoritos.json"

    carpeta = tmp_path / "inexistente"

    with pytest.raises(ValueError):
        agregar_favorito(carpeta, registro)

    assert not registro.exists()


def test_persistencia_y_permisos(tmp_path):
    """Comprueba el almacenamiento y los permisos privados."""
    registro = tmp_path / "favoritos.json"

    carpeta1 = tmp_path / "Documentos"
    carpeta2 = tmp_path / "Respaldos"

    carpeta1.mkdir()
    carpeta2.mkdir()

    favoritos = [
        str(carpeta1),
        str(carpeta2),
    ]

    guardar_favoritos(favoritos, registro)

    assert cargar_favoritos(registro) == favoritos
    assert stat.S_IMODE(registro.stat().st_mode) == 0o600
