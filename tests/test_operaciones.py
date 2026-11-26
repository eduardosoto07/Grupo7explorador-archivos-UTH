
import pytest

from operaciones import (
    copiar_archivo,
    crear_carpeta,
    mover_archivo,
    renombrar_archivo,
)


def test_copiar_archivo(tmp_path):
    """Comprueba que se pueda copiar un archivo."""
    origen = tmp_path / "original.txt"
    destino = tmp_path / "copia.txt"

    origen.write_text("Contenido de prueba")

    copiar_archivo(origen, destino)

    assert origen.exists()
    assert destino.exists()
    assert destino.read_text() == origen.read_text()


def test_mover_archivo(tmp_path):
    """Comprueba que se pueda mover un archivo."""
    origen = tmp_path / "original.txt"
    destino = tmp_path / "movido.txt"

    origen.write_text("Archivo para mover")

    mover_archivo(origen, destino)

    assert not origen.exists()
    assert destino.exists()
    assert destino.read_text() == "Archivo para mover"


def test_renombrar_archivo(tmp_path):
    """Comprueba el cambio de nombre."""
    origen = tmp_path / "anterior.txt"
    destino = tmp_path / "nuevo.txt"

    origen.write_text("Contenido original")

    renombrar_archivo(origen, "nuevo.txt")

    assert not origen.exists()
    assert destino.exists()
    assert destino.read_text() == "Contenido original"


def test_crear_carpeta(tmp_path):
    """Comprueba la creacion de directorios."""
    carpeta = tmp_path / "Documentos"

    crear_carpeta(carpeta)

    assert carpeta.exists()
    assert carpeta.is_dir()


def test_rechazar_sobrescritura(tmp_path):
    """Comprueba la proteccion de archivos existentes."""
    origen = tmp_path / "original.txt"
    destino = tmp_path / "existente.txt"

    origen.write_text("Contenido nuevo")
    destino.write_text("Contenido protegido")

    with pytest.raises((FileExistsError, ValueError)):
        copiar_archivo(origen, destino)

    assert destino.read_text() == "Contenido protegido"
    assert origen.exists()


def test_rechazar_movimiento_duplicado(tmp_path):
    """Comprueba que mover no sobrescriba archivos."""
    origen = tmp_path / "origen.txt"
    destino = tmp_path / "destino.txt"

    origen.write_text("Archivo original")
    destino.write_text("Archivo protegido")

    with pytest.raises((FileExistsError, ValueError)):
        mover_archivo(origen, destino)

    assert origen.exists()
    assert origen.read_text() == "Archivo original"
    assert destino.read_text() == "Archivo protegido"
