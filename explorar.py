# Primeiras perguntas com pandas, antes de abrir o Power BI
# Uso: python explorar.py
import pandas as pd

df = pd.read_csv("saida/acidentes.csv", parse_dates=["data"])
pd.set_option("display.width", 120)

print("1. Acidentes e mortes por ano")
ano = df.groupby(df["data"].dt.year)
print(ano.agg(acidentes=("id", "size"), mortos=("mortos", "sum")), "\n")

print("2. Mortos a cada 100 acidentes, por fase do dia")
fase = df.groupby("fase_dia").agg(acidentes=("id", "size"), mortos=("mortos", "sum"))
print((fase.assign(mortos_por_100=100 * fase.mortos / fase.acidentes)
          .sort_values("mortos_por_100", ascending=False).round(1)), "\n")

print("3. Tipos de acidente mais letais (mínimo de 500 casos)")
tipo = df.groupby("tipo_acidente").agg(acidentes=("id", "size"), mortos=("mortos", "sum"))
tipo = tipo[tipo.acidentes >= 500]
tipo = tipo.assign(mortos_por_100=100 * tipo.mortos / tipo.acidentes)
print(tipo.sort_values("mortos_por_100", ascending=False).head(8).round(1), "\n")

print("4. Os 10 trechos de 10 km com mais mortes")
print(df.groupby(["trecho", "uf"]).agg(acidentes=("id", "size"), mortos=("mortos", "sum"))
        .sort_values("mortos", ascending=False).head(10), "\n")

print("5. Dia da semana x hora: onde se concentram as mortes (top 5)")
calor = df.groupby(["dia_semana", "hora"])["mortos"].sum()
print(calor.sort_values(ascending=False).head(5))
