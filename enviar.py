import os
import smtplib
from email.message import EmailMessage
from pathlib import Path

import pandas as pd
from dotenv import load_dotenv

carpeta = Path(__file__).parent
load_dotenv(carpeta / ".env")

usuario = os.environ["GMAIL_USUARIO"]
clave = os.environ["GMAIL_CLAVE_APP"].replace(" ", "")

fila = pd.read_csv(carpeta / "resumen_ia.csv").iloc[-1]

correo = EmailMessage()
correo["Subject"] = f"Monitor económico - {fila['fecha_generado']}"
correo["From"] = usuario
correo["To"] = usuario  # por ahora, solo a ti
correo.set_content(
    f"{fila['resumen']}\n\n"
    "Fuente: Banco de México (SIE).\n"
    "Redactado con IA; cifras verificadas automáticamente."
)

with smtplib.SMTP_SSL("smtp.gmail.com", 465, timeout=30) as servidor:
    servidor.login(usuario, clave)
    servidor.send_message(correo)

print("Correo enviado.")