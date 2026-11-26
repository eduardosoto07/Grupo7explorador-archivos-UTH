
import json
import stat

import pytest

from configuracion import (
    Configuracion,
    cargar_configuracion,
    guardar_configuracion,
)


def test_configuracion_predeterminada(tmp_path):
    """Comprueba los valores cuando no existe configuracion."""
    ruta = tmp_path / "configuracion.json"

    config = cargar_configuracion(ruta)

    assert config.criterio == "nombre"
    assert config.descendente is False
    assert config.mostrar_ocultos is False


def test_guardar_configuracion(tmp_path):
    """Comprueba la creacion del archivo JSON."""
    ruta = tmp_path / "configuracion.json"

    config = Configuracion(
        criterio="tamano",
        descendente=True,
        mostrar_ocultos=True,
    )

    guardar_configuracion(config, ruta)

    assert ruta.exists()

    datos = json.loads(
        ruta.read_text(encoding="utf-8")
    )

    assert datos["criterio"] == "tamano"
    assert datos["descendente"] is True
    assert datos["mostrar_ocultos"] is True


def test_recuperar_configuracion(tmp_path):
    """Comprueba la persistencia de las preferencias."""
    ruta = tmp_path / "configuracion.json"

    original = Configuracion(
        criterio="fecha",
        descendente=True,
        mostrar_ocultos=True,
    )

    guardar_configuracion(original, ruta)

    recuperada = cargar_configuracion(ruta)

    assert recuperada == original


def test_configuracion_json_invalido(tmp_path):
    """Comprueba la recuperacion ante un JSON danado."""
    ruta = tmp_path / "configuracion.json"

    ruta.write_text(
        "Contenido JSON incorrecto",
        encoding="utf-8",
    )

    config = cargar_configuracion(ruta)

    assert config == Configuracion()


def test_rechazar_criterio_invalido(tmp_path):
    """Impide guardar criterios de ordenamiento invalidos."""
    ruta = tmp_path / "configuracion.json"

    config = Configuracion(
        criterio="incorrecto",
    )

    with pytest.raises(ValueError):
        guardar_configuracion(config, ruta)

    assert not ruta.exists()


def test_permisos_configuracion(tmp_path):
    """Comprueba los permisos privados del archivo JSON."""
    ruta = tmp_path / "configuracion.json"

    guardar_configuracion(
        Configuracion(),
        ruta,
    )

    permisos = stat.S_IMODE(
        ruta.stat().st_mode
    )

    assert permisos == 0o600
