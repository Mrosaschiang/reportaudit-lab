import sqlite3
import re
import pytest
from unittest.mock import patch

from reporte_auditoria import (
    cargar_configuracion,
    buscar_reportes_cliente,
    convertir_a_pdf,
    hash_password_legacy,
    notificar_cliente,
)


def test_yaml(tmp_path):
    archivo = tmp_path / "config.yaml"
    archivo.write_text("servicio: ReportAudit")
    assert cargar_configuracion(archivo)["servicio"] == "ReportAudit"


def test_yaml_inseguro(tmp_path):
    archivo = tmp_path / "config.yaml"
    archivo.write_text("!!python/object:builtins.object {}")
    with pytest.raises(Exception):
        cargar_configuracion(archivo)


def test_sql(tmp_path):
    db = tmp_path / "test.db"

    with sqlite3.connect(db) as con:
        con.execute(
            "CREATE TABLE reportes (id INTEGER, cliente TEXT, monto REAL)"
        )
        con.execute(
            "INSERT INTO reportes VALUES (?, ?, ?)",
            (1, "o'brien_ltd", 700)
        )

    assert len(buscar_reportes_cliente("o'brien_ltd", str(db))) == 1
    assert buscar_reportes_cliente("desconocido", str(db)) == []


def test_pdf_valido():
    with patch("reporte_auditoria.subprocess.run") as run:
        assert convertir_a_pdf("informe.html") == "informe.html.pdf"
        run.assert_called_once_with(
            ["wkhtmltopdf", "informe.html", "informe.html.pdf"],
            check=False
        )


@pytest.mark.parametrize("archivo", [
    "informe final.html",
    "../informe.html",
    "informe.txt",
    "",
])
def test_pdf_invalido(archivo):
    with pytest.raises(ValueError):
        convertir_a_pdf(archivo)


def test_pdf_sin_programa():
    with patch(
        "reporte_auditoria.subprocess.run",
        side_effect=FileNotFoundError
    ):
        assert convertir_a_pdf("informe.html") == "informe.html.pdf"


def test_hash():
    primero = hash_password_legacy("password")
    segundo = hash_password_legacy("password")

    assert primero != segundo
    assert re.fullmatch(r"[a-f0-9]{32}:[a-f0-9]{64}", primero)


def test_notificacion():
    assert notificar_cliente("test@example.com", "Prueba") is True
