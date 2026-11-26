
import pytest

from permisos import (
    cambiar_permisos,
    obtener_permisos,
    validar_permisos,
)


def test_obtener_permisos(tmp_path):
    """Comprueba la obtencion de permisos octales."""
    archivo = tmp_path / "documento.txt"
    archivo.touch()
    archivo.chmod(0o644)

    assert obtener_permisos(archivo) == "644"


def test_cambiar_permisos_archivo(tmp_path):
    """Comprueba el cambio de permisos de un archivo."""
    archivo = tmp_path / "documento.txt"
    archivo.write_text("Contenido protegido")
    archivo.chmod(0o644)

    resultado = cambiar_permisos(archivo, "755")

    assert resultado == "755"
    assert obtener_permisos(archivo) == "755"
    assert archivo.read_text() == "Contenido protegido"


def test_cambiar_permisos_directorio(tmp_path):
    """Comprueba el cambio de permisos de una carpeta."""
    carpeta = tmp_path / "Documentos"
    carpeta.mkdir()

    resultado = cambiar_permisos(carpeta, "700")

    assert resultado == "700"
    assert obtener_permisos(carpeta) == "700"
    assert carpeta.is_dir()


def test_validar_permisos():
    """Comprueba la conversion de permisos octales."""
    assert validar_permisos("644") == 0o644
    assert validar_permisos("755") == 0o755
    assert validar_permisos("600") == 0o600
    assert validar_permisos("700") == 0o700


def test_rechazar_permisos_invalidos(tmp_path):
    """Comprueba el rechazo de permisos incorrectos."""
    archivo = tmp_path / "documento.txt"
    archivo.touch()
    archivo.chmod(0o644)

    for permisos in ("999", "abc", "64", "0755", ""):
        with pytest.raises(ValueError):
            cambiar_permisos(archivo, permisos)

        assert obtener_permisos(archivo) == "644"


def test_rechazar_enlace_simbolico(tmp_path):
    """Impide cambiar permisos mediante enlaces simbolicos."""
    archivo = tmp_path / "documento.txt"
    archivo.touch()
    archivo.chmod(0o644)

    enlace = tmp_path / "enlace.txt"
    enlace.symlink_to(archivo)

    with pytest.raises(ValueError):
        cambiar_permisos(enlace, "777")

    assert enlace.is_symlink()
    assert obtener_permisos(archivo) == "644"
