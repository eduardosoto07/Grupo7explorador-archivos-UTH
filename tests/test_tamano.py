
import pytest

from tamano import calcular_tamano


def test_tamano_archivo(tmp_path):
    """Comprueba el tamano de un archivo individual."""
    archivo = tmp_path / "documento.txt"
    archivo.write_bytes(b"A" * 1024)

    assert calcular_tamano(archivo) == 1024


def test_tamano_carpeta_vacia(tmp_path):
    """Comprueba el tamano de una carpeta vacia."""
    carpeta = tmp_path / "Documentos"
    carpeta.mkdir()

    assert calcular_tamano(carpeta) == 0


def test_tamano_carpeta(tmp_path):
    """Comprueba la suma de los archivos de una carpeta."""
    (tmp_path / "archivo1.txt").write_bytes(b"A" * 1024)
    (tmp_path / "archivo2.txt").write_bytes(b"B" * 2048)

    assert calcular_tamano(tmp_path) == 3072


def test_tamano_recursivo(tmp_path):
    """Comprueba el calculo dentro de subdirectorios."""
    (tmp_path / "archivo1.txt").write_bytes(b"A" * 1024)
    (tmp_path / "archivo2.txt").write_bytes(b"B" * 2048)

    subcarpeta = tmp_path / "Respaldos"
    subcarpeta.mkdir()

    (subcarpeta / "archivo3.txt").write_bytes(b"C" * 4096)

    assert calcular_tamano(tmp_path) == 7168


def test_ignorar_enlaces_simbolicos(tmp_path):
    """Evita contar archivos y carpetas mediante enlaces."""
    archivo = tmp_path / "documento.txt"
    archivo.write_bytes(b"A" * 1024)

    enlace = tmp_path / "enlace.txt"
    enlace.symlink_to(archivo)

    enlace_carpeta = tmp_path / "enlace_carpeta"
    enlace_carpeta.symlink_to(
        tmp_path,
        target_is_directory=True,
    )

    assert calcular_tamano(tmp_path) == 1024

    with pytest.raises(ValueError):
        calcular_tamano(enlace)


def test_rechazar_ruta_inexistente(tmp_path):
    """Comprueba el rechazo de rutas inexistentes."""
    ruta = tmp_path / "inexistente"

    with pytest.raises(FileNotFoundError):
        calcular_tamano(ruta)
