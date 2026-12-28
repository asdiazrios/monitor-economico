import os
import smtplib
import subprocess
import sys
from datetime import date, datetime
from email.message import EmailMessage
from pathlib import Path

import pandas as pd
from dotenv import load_dotenv

carpeta = Path(__file__).parent
load_dotenv(carpeta / ".env")


def anotar(mensaje):
    with open(carpeta / "registro.log", "a", encoding="utf-8") as archivo:
        archivo.write(f"{datetime.now():%d/%m/%Y %H:%M} {mensaje}\n")
    print(mensaje)


def correr(script):
    subprocess.run([sys.executable, str(carpeta / script)], check=True,
                   capture_output=True, encoding="utf-8", errors="replace",
                   env={**os.environ, "PYTHONIOENCODING": "utf-8"},
                   timeout=180)
    anotar(f"OK: {script}")


def resumen_de_respaldo():
    datos = pd.read_csv(carpeta / "resumen.csv").set_index("serie")
    fx = datos.loc["Tipo de cambio FIX"]
    tasa = datos.loc["Tasa objetivo"]
    pct = fx["cambio_pct"]
    verbo = "subió" if pct > 0 else "bajó" if pct < 0 else "no cambió"
    cambio = f" {abs(pct):.2f}%" if pct != 0 else ""
    fecha = pd.to_datetime(fx["fecha_actual"]).strftime("%d/%m/%Y")
    verbo_tasa = ("subió a" if tasa["cambio"] > 0 else
                  "bajó a" if tasa["cambio"] < 0 else "se mantuvo en")
    texto = (f"El dólar {verbo}{cambio} en la semana y quedó en "
             f"${fx['valor_actual']:.2f} al {fecha}. La tasa objetivo "
             f"{verbo_tasa} {tasa['valor_actual']:.2f}%.")
    pd.DataFrame([{"fecha_generado": date.today(), "resumen": texto,
                   "origen": "respaldo"}]).to_csv(
        carpeta / "resumen_ia.csv", index=False, encoding="utf-8-sig")


def avisar(detalle):
    usuario = os.environ["GMAIL_USUARIO"]
    correo = EmailMessage()
    correo["Subject"] = "Falló el monitor económico"
    correo["From"] = correo["To"] = usuario
    correo.set_content(detalle)
    with smtplib.SMTP_SSL("smtp.gmail.com", 465, timeout=30) as servidor:
        servidor.login(usuario, os.environ["GMAIL_CLAVE_APP"].replace(" ", ""))
        servidor.send_message(correo)


try:
    correr("descargar.py")
    correr("calcular.py")
    try:
        correr("resumen_ia.py")
    except subprocess.SubprocessError:
        resumen_de_respaldo()
        anotar("La IA falló; se usó el resumen de respaldo")
    correr("enviar.py")
except Exception as error:
    paso = getattr(error, "cmd", ["", "desconocido"])[-1]
    anotar(f"ERROR en {paso}: {type(error).__name__}")
    avisar(f"Falló el paso: {paso}. Revisa registro.log.")