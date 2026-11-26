
from pwd import getpwuid

from utilidades import formatear_tamano, obtener_informacion


def test_formatear_tamano():
    """Comprueba la conversion de unidades de almacenamiento."""
    assert formatear_tamano(0) == "0.00 B"
    assert formatear_tamano(512) == "512.00 B"
    assert formatear_tamano(1024) == "1.00 KB"
    assert formatear_tamano(2048) == "2.00 KB"
    assert formatear_tamano(1048576) == "1.00 MB"
    assert formatear_tamano(1073741824) == "1.00 GB"


def test_obtener_informacion(tmp_path):
    """Comprueba las propiedades de un archivo."""
    archivo = tmp_path / "documento.txt"

    archivo.write_bytes(b"1234567890")
    archivo.chmod(0o644)

    informacion = obtener_informacion(archivo)

    propietario = getpwuid(archivo.stat().st_uid).pw_name

    assert informacion["nombre"] == "documento.txt"
    assert informacion["tamano"] == "10.00 B"
    assert informacion["permisos"] == "rw-r--r--"
    assert informacion["propietario"] == propietario
    assert informacion["fecha"]
