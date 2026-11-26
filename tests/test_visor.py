
import pytest

from visor import LIMITE_BYTES, leer_archivo


def test_leer_archivo_texto(tmp_path):
    """Comprueba la lectura de archivos de texto."""
    archivo = tmp_path / "documento.txt"

    archivo.write_text(
        "Primera linea\nSegunda linea\nTercera linea",
        encoding="utf-8",
    )

    resultado = leer_archivo(archivo)

    assert resultado == [
        "Primera linea",
        "Segunda linea",
        "Tercera linea",
    ]


def test_leer_archivo_vacio(tmp_path):
    """Comprueba la lectura de un archivo vacio."""
    archivo = tmp_path / "vacio.txt"
    archivo.touch()

    resultado = leer_archivo(archivo)

    assert resultado == []


def test_rechazar_archivo_binario(tmp_path):
    """Comprueba el rechazo de archivos binarios."""
    archivo = tmp_path / "binario.bin"

    archivo.write_bytes(b"\x00\x01\x02\x03")

    with pytest.raises(
        ValueError,
        match="No se permiten archivos binarios",
    ):
        leer_archivo(archivo)


def test_rechazar_archivo_grande(tmp_path):
    """Comprueba el limite de lectura del visor."""
    archivo = tmp_path / "grande.txt"

    archivo.write_bytes(
        b"A" * (LIMITE_BYTES + 1)
    )

    with pytest.raises(
        ValueError,
        match="supera el limite",
    ):
        leer_archivo(archivo)
