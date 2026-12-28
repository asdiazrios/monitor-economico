import os
from datetime import date, timedelta
from pathlib import Path

import pandas as pd
import requests
from dotenv import load_dotenv

carpeta = Path(__file__).parent
load_dotenv(carpeta / ".env")
token = os.environ["BANXICO_TOKEN"]

series = {"SF43718": "Tipo de cambio FIX", "SF61745": "Tasa objetivo"}
fin = date.today()
inicio = fin - timedelta(days=730)

url = ("https://www.banxico.org.mx/SieAPIRest/service/v1/"
       f"series/{','.join(series)}/datos/{inicio}/{fin}")

respuesta = requests.get(url, headers={"Bmx-Token": token}, timeout=30)
respuesta.raise_for_status()

filas = []
for serie in respuesta.json()["bmx"]["series"]:
    for dato in serie["datos"]:
        filas.append({"fecha": dato["fecha"],
                      "serie": series[serie["idSerie"]],
                      "valor": dato["dato"]})

df = pd.DataFrame(filas)
df["fecha"] = pd.to_datetime(df["fecha"], format="%d/%m/%Y")
df["valor"] = pd.to_numeric(df["valor"], errors="coerce")
df = df.dropna().sort_values(["serie", "fecha"])

df.to_csv(carpeta / "indicadores.csv", index=False, encoding="utf-8-sig")

print(df.groupby("serie")["fecha"].agg(["count", "min", "max"]))