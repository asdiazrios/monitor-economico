from pathlib import Path

import pandas as pd

carpeta = Path(__file__).parent
df = pd.read_csv(carpeta / "indicadores.csv", parse_dates=["fecha"])

filas = []
for nombre, datos in df.groupby("serie"):
    datos = datos.sort_values("fecha")
    actual = datos.iloc[-1]
    limite = actual["fecha"] - pd.Timedelta(days=7)
    anterior = datos[datos["fecha"] <= limite].iloc[-1]
    cambio = actual["valor"] - anterior["valor"]

    # La tasa ya es un porcentaje: su cambio se mide en puntos
    pct = None
    if nombre == "Tipo de cambio FIX":
        pct = round(cambio / anterior["valor"] * 100, 2)

    filas.append({"serie": nombre,
                  "fecha_actual": actual["fecha"].date(),
                  "valor_actual": actual["valor"],
                  "fecha_anterior": anterior["fecha"].date(),
                  "valor_anterior": anterior["valor"],
                  "cambio": round(cambio, 4),
                  "cambio_pct": pct})

resumen = pd.DataFrame(filas)
resumen.to_csv(carpeta / "resumen.csv", index=False, encoding="utf-8-sig")
print(resumen.T)