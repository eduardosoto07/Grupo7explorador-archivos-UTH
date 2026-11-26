
from buscador import buscar_archivos


def test_buscar_por_nombre(tmp_path):
    """Comprueba la busqueda por nombre parcial."""
    documento = tmp_path / "documento.txt"
    imagen = tmp_path / "imagen.png"

    documento.touch()
    imagen.touch()

    resultados = buscar_archivos(tmp_path, "doc")

    assert resultados == [documento]


def test_busqueda_recursiva(tmp_path):
    """Comprueba la busqueda dentro de subdirectorios."""
    carpeta = tmp_path / "Documentos"
    carpeta.mkdir()

    archivo = carpeta / "informe.txt"
    archivo.touch()

    resultados = buscar_archivos(tmp_path, ".txt")

    assert archivo in resultados
    assert len(resultados) == 1


def test_busqueda_sin_distinguir_mayusculas(tmp_path):
    """Comprueba la busqueda sin distinguir mayusculas."""
    archivo = tmp_path / "Documento.TXT"
    archivo.touch()

    resultados = buscar_archivos(
        tmp_path,
        "DOCUMENTO",
    )

    assert resultados == [archivo]


def test_busqueda_sin_resultados(tmp_path):
    """Comprueba que una busqueda sin coincidencias sea valida."""
    archivo = tmp_path / "documento.txt"
    archivo.touch()

    resultados = buscar_archivos(
        tmp_path,
        "archivo_inexistente",
    )

    assert resultados == []
