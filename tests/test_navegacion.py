
from navegacion import (
    entrar_directorio,
    listar_archivos,
    mover_seleccion,
    regresar_directorio,
)


def test_listar_archivos(tmp_path):
    """Comprueba que se puedan listar archivos."""
    archivo = tmp_path / "documento.txt"
    archivo.write_text("Contenido de prueba")

    resultados = listar_archivos(tmp_path)

    assert archivo in resultados


def test_ocultar_archivos(tmp_path):
    """Comprueba que los archivos ocultos no aparezcan."""
    visible = tmp_path / "visible.txt"
    oculto = tmp_path / ".oculto.txt"

    visible.touch()
    oculto.touch()

    resultados = listar_archivos(tmp_path)

    assert visible in resultados
    assert oculto not in resultados


def test_mostrar_archivos_ocultos(tmp_path):
    """Comprueba que se puedan mostrar archivos ocultos."""
    oculto = tmp_path / ".oculto.txt"
    oculto.touch()

    resultados = listar_archivos(
        tmp_path,
        mostrar_ocultos=True,
    )

    assert oculto in resultados


def test_ordenar_por_nombre(tmp_path):
    """Comprueba el orden alfabetico."""
    (tmp_path / "z.txt").touch()
    (tmp_path / "a.txt").touch()
    (tmp_path / "m.txt").touch()

    resultados = listar_archivos(
        tmp_path,
        criterio="nombre",
    )

    nombres = [archivo.name for archivo in resultados]

    assert nombres == ["a.txt", "m.txt", "z.txt"]


def test_ordenar_por_tamano(tmp_path):
    """Comprueba el ordenamiento por tamano."""
    pequeno = tmp_path / "pequeno.txt"
    grande = tmp_path / "grande.txt"

    pequeno.write_bytes(b"123")
    grande.write_bytes(b"123456789")

    resultados = listar_archivos(
        tmp_path,
        criterio="tamano",
    )

    assert resultados == [pequeno, grande]


def test_orden_descendente(tmp_path):
    """Comprueba el orden alfabetico descendente."""
    (tmp_path / "a.txt").touch()
    (tmp_path / "z.txt").touch()

    resultados = listar_archivos(
        tmp_path,
        criterio="nombre",
        descendente=True,
    )

    nombres = [archivo.name for archivo in resultados]

    assert nombres == ["z.txt", "a.txt"]


def test_mover_seleccion():
    """Comprueba los limites de la seleccion."""
    assert mover_seleccion(0, 1, 5) == 1
    assert mover_seleccion(0, -1, 5) == 0
    assert mover_seleccion(4, 1, 5) == 4
    assert mover_seleccion(0, 1, 0) == 0


def test_entrar_directorio(tmp_path):
    """Comprueba el acceso a una carpeta."""
    carpeta = tmp_path / "Documentos"
    carpeta.mkdir()

    assert entrar_directorio(carpeta) == carpeta


def test_rechazar_archivo_como_directorio(tmp_path):
    """Comprueba que un archivo no sea tratado como carpeta."""
    archivo = tmp_path / "documento.txt"
    archivo.touch()

    assert entrar_directorio(archivo) is None


def test_regresar_directorio(tmp_path):
    """Comprueba el regreso al directorio padre."""
    carpeta = tmp_path / "Documentos"
    carpeta.mkdir()

    assert regresar_directorio(carpeta) == tmp_path
