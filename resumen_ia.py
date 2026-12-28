import re
from datetime import date
from pathlib import Path

import pandas as pd
from dotenv import load_dotenv
from google import genai

carpeta = Path(__file__).parent
load_dotenv(carpeta / ".env")

datos = pd.read_csv(carpeta / "resumen.csv").set_index("serie")
fx = datos.loc["Tipo de cambio FIX"]
tasa = datos.loc["Tasa objetivo"]

tc = f"{fx['valor_actual']:.2f}"
pct = f"{abs(fx['cambio_pct']):.2f}"
obj = f"{tasa['valor_actual']:.2f}"
fecha = pd.to_datetime(fx["fecha_actual"]).strftime("%d/%m/%Y")

if fx["cambio_pct"] > 0:
    verbo_tc, hecho_tc = "subió", f"subió {pct}%"
elif fx["cambio_pct"] < 0:
    verbo_tc, hecho_tc = "bajó", f"bajó {pct}%"
else:
    verbo_tc, hecho_tc = "no cambió", "no cambió"

if tasa["cambio"] > 0:
    verbo_tasa = "subió"
elif tasa["cambio"] < 0:
    verbo_tasa = "bajó"
else:
    verbo_tasa = "se mantuvo"

pedido = f"""Escribe en español un resumen de máximo 3 oraciones
para el área de finanzas de una empresa que importa en dólares.
Datos:
- El dólar {hecho_tc} en la semana y quedó en ${tc} al {fecha}.
- La tasa objetivo {verbo_tasa} en {obj}%.
Usa las palabras "{verbo_tc}" y "{verbo_tasa}".
Usa solo estas cifras, igual como están escritas, y la fecha en
formato dd/mm/aaaa. No inventes causas ni hagas pronósticos."""

client = genai.Client()
respuesta = client.interactions.create(model="gemini-3.5-flash-lite",
                                       input=pedido)
texto = " ".join(respuesta.output_text.split())
print(texto)

# Verificación: las cifras del texto deben ser las calculadas
sin_fechas = re.sub(r"\d{2}/\d{2}/\d{4}", "", texto)
encontradas = set(re.findall(r"\d+(?:\.\d+)?", sin_fechas))
esperadas = {tc, obj}
if fx["cambio_pct"] != 0:
    esperadas.add(pct)

if (encontradas != esperadas or verbo_tc not in texto
        or verbo_tasa not in texto):
    raise SystemExit("El texto no pasó la verificación. No se guardó.")

pd.DataFrame([{"fecha_generado": date.today(), "resumen": texto}]).to_csv(
    carpeta / "resumen_ia.csv", index=False, encoding="utf-8-sig")
print("Verificado y guardado.")