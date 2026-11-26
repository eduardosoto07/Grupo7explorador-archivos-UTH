
import pytest

import papelera
from papelera import (
    enviar_papelera,
    listar_papelera,
    restaurar_archivo,
)


@pytest.fixture
def papelera_temporal(tmp_path, monkeypatch):
    """Configura una papelera exclusiva para las pruebas."""
    ruta = tmp_path / ".papelera-pruebas"

    monkeypatch.setattr(
        papelera,
        "RUTA_PAPELERA",
        ruta,
    )

    return ruta


def test_enviar_papelera(tmp_path, papelera_temporal):
    """Comprueba la eliminacion segura de un archivo."""
    archivo = tmp_path / "documento.txt"
    archivo.write_text("Contenido protegido")

    destino = enviar_papelera(archivo)

    assert not archivo.exists()
    assert destino.exists()
    assert destino.is_relative_to(papelera_temporal)
    assert destino.read_text() == "Contenido protegido"


def test_listar_papelera(tmp_path, papelera_temporal):
    """Comprueba el registro de los archivos eliminados."""
    archivo = tmp_path / "documento.txt"
    archivo.write_text("Archivo de prueba")

    enviar_papelera(archivo)

    elementos = listar_papelera()

    assert len(elementos) == 1
    assert elementos[0]["nombre"] == "documento.txt"
    assert elementos[0]["ruta_original"] == str(archivo)
    assert "identificador" in elementos[0]
    assert "fecha_eliminacion" in elementos[0]


def test_restaurar_archivo(tmp_path, papelera_temporal):
    """Comprueba la restauracion sin perder contenido."""
    archivo = tmp_path / "recuperar.txt"
    archivo.write_text("Contenido original")

    enviar_papelera(archivo)

    elementos = listar_papelera()

    destino = restaurar_archivo(
        elementos[0]["identificador"]
    )

    assert destino == archivo
    assert archivo.exists()
    assert archivo.read_text() == "Contenido original"
    assert listar_papelera() == []


def test_rechazar_restauracion_duplicada(
    tmp_path, papelera_temporal
):
    """Evita sobrescribir un archivo durante la restauracion."""
    archivo = tmp_path / "documento.txt"
    archivo.write_text("Contenido original")

    destino = enviar_papelera(archivo)

    elementos = listar_papelera()
    identificador = elementos[0]["identificador"]

    archivo.write_text("Contenido nuevo")

    with pytest.raises((FileExistsError, ValueError)):
        restaurar_archivo(identificador)

    assert archivo.read_text() == "Contenido nuevo"
    assert destino.exists()
    assert destino.read_text() == "Contenido original"
    assert len(listar_papelera()) == 1
