"""ReportAudit: lógica de negocio del servicio de auditoría."""

import hashlib
import os
import re
import sqlite3
import subprocess

import yaml

NOTIFICATION_API_KEY = os.environ.get(
    "REPORTAUDIT_NOTIFICATION_API_KEY", ""
)
SMTP_PASSWORD = os.environ.get(
    "REPORTAUDIT_SMTP_PASSWORD", ""
)

RUTA_DB = os.path.join(
    os.path.dirname(__file__), "..", "reportes.db"
)

NOMBRE_HTML_VALIDO = re.compile(
    r"^[A-Za-z0-9_][A-Za-z0-9_.-]*\.html$"
)


def cargar_configuracion(ruta_config):
    """Carga la configuración YAML de forma segura."""
    with open(ruta_config, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)


def buscar_reportes_cliente(nombre_cliente, ruta_db=RUTA_DB):
    """Consulta los reportes mediante parámetros SQL."""
    conexion = sqlite3.connect(ruta_db)
    try:
        cursor = conexion.cursor()
        cursor.execute(
            "SELECT * FROM reportes WHERE cliente = ?",
            (nombre_cliente,)
        )
        return cursor.fetchall()
    finally:
        conexion.close()


def convertir_a_pdf(nombre_archivo):
    """Convierte HTML a PDF sin utilizar una shell."""
    if not NOMBRE_HTML_VALIDO.fullmatch(nombre_archivo):
        raise ValueError("Nombre de archivo no válido")

    salida = nombre_archivo + ".pdf"

    try:
        subprocess.run(
            ["wkhtmltopdf", nombre_archivo, salida],
            check=False
        )
    except FileNotFoundError:
        print("Aviso: wkhtmltopdf no está instalado.")

    return salida


def hash_password_legacy(password):
    """Genera un hash seguro con sal aleatoria."""
    sal = os.urandom(16)
    derivado = hashlib.pbkdf2_hmac(
        "sha256", password.encode(), sal, 600_000
    )
    return sal.hex() + ":" + derivado.hex()


def notificar_cliente(email, mensaje):
    """Registra el estado sin exponer credenciales."""
    estado = "configured" if NOTIFICATION_API_KEY else "not configured"
    print(f"[NotifyAPI: {estado}] Notification requested")
    return True
