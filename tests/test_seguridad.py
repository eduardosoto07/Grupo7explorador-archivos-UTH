
import stat

import pytest

import papelera
from operaciones import (
    copiar_archivo,
    mover_archivo,
    renombrar_archivo,
)


def test_impedir_copia_recursiva(tmp_path):
    """Impide copiar una carpeta dentro de si misma."""
    origen = tmp_path / "carpeta"
    origen.mkdir()

    destino = origen / "subcarpeta"

    with pytest.raises(ValueError):
        copiar_archivo(origen, destino)

    assert origen.exists()
    assert not destino.exists()


def test_impedir_movimiento_recursivo(tmp_path):
    """Impide mover una carpeta dentro de si misma."""
    origen = tmp_path / "carpeta"
    origen.mkdir()

    destino = origen / "subcarpeta"

    with pytest.raises(ValueError):
        mover_archivo(origen, destino)

    assert origen.exists()
    assert not destino.exists()


def test_rechazar_origen_inexistente(tmp_path):
    """Impide copiar archivos que no existen."""
    origen = tmp_path / "inexistente.txt"
    destino = tmp_path / "copia.txt"

    with pytest.raises(FileNotFoundError):
        copiar_archivo(origen, destino)

    assert not destino.exists()


def test_rechazar_nombre_invalido(tmp_path):
    """Impide utilizar rutas como nombres de archivos."""
    archivo = tmp_path / "documento.txt"
    archivo.write_text("Contenido protegido")

    with pytest.raises(ValueError):
        renombrar_archivo(archivo, "../nuevo.txt")

    assert archivo.exists()
    assert archivo.read_text() == "Contenido protegido"


def test_permisos_papelera(tmp_path, monkeypatch):
    """Comprueba los permisos privados de la papelera."""
    ruta = tmp_path / ".papelera"

    monkeypatch.setattr(
        papelera,
        "RUTA_PAPELERA",
        ruta,
    )

    archivo = tmp_path / "documento.txt"
    archivo.write_text("Contenido protegido")

    destino = papelera.enviar_papelera(archivo)
    registro = destino.parent / "informacion.json"

    assert stat.S_IMODE(ruta.stat().st_mode) == 0o700
    assert stat.S_IMODE(destino.parent.stat().st_mode) == 0o700
    assert stat.S_IMODE(registro.stat().st_mode) == 0o600
    assert destino.exists()


def test_rechazar_papelera_simbolica(
    tmp_path, monkeypatch
):
    """Impide utilizar un enlace simbolico como papelera."""
    directorio = tmp_path / "directorio_real"
    directorio.mkdir()

    enlace = tmp_path / ".papelera"
    enlace.symlink_to(
        directorio,
        target_is_directory=True,
    )

    monkeypatch.setattr(
        papelera,
        "RUTA_PAPELERA",
        enlace,
    )

    with pytest.raises(ValueError):
        papelera.inicializar_papelera()

    assert enlace.is_symlink()
    assert directorio.exists()
    assert list(directorio.iterdir()) == []
