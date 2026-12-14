# Junta os arquivos de acidentes da PRF (zip ou csv) e grava uma base limpa
# para o Power BI
# Uso (no terminal do VS Code): python preparar.py
import glob, io, os, zipfile
import pandas as pd

COLUNAS = ["id", "data_inversa", "horario", "uf", "br", "km", "municipio",
           "causa_acidente", "tipo_acidente", "classificacao_acidente", "fase_dia",
           "condicao_metereologica", "tipo_pista", "tracado_via", "pessoas", "mortos",
           "feridos_graves", "feridos_leves", "veiculos", "latitude", "longitude"]

def le_csv(conteudo):
    for enc in ("utf-8", "latin-1"):          # a PRF já publicou nos dois formatos
        try:
            return pd.read_csv(io.BytesIO(conteudo), sep=";", dtype=str,
                               encoding=enc)
        except UnicodeDecodeError:
            continue

partes = []
for arq in sorted(glob.glob("dados/brutos/*")):
    if arq.lower().endswith(".zip"):
        with zipfile.ZipFile(arq) as z:
            conteudos = [z.read(n) for n in z.namelist()
                         if n.lower().endswith(".csv")]
    else:
        conteudos = [open(arq, "rb").read()]
    for c in conteudos:
        df = le_csv(c)
        df.columns = [col.strip().lower() for col in df.columns]
        partes.append(df[[col for col in COLUNAS if col in df.columns]])
        print(f"{os.path.basename(arq)}: {len(df):,} acidentes")

base = pd.concat(partes, ignore_index=True).drop_duplicates(subset="id")

# Datas: a PRF já usou aaaa-mm-dd e dd/mm/aaaa
texto = base["data_inversa"]
base["data"] = pd.to_datetime(texto, format="%Y-%m-%d", errors="coerce")
base["data"] = base["data"].fillna(
    pd.to_datetime(texto, format="%d/%m/%Y", errors="coerce"))
base["hora"] = pd.to_numeric(base["horario"].str[:2], errors="coerce")

# Números: vírgula decimal e campos vazios
for col in ["km", "latitude", "longitude"]:
    base[col] = pd.to_numeric(base[col].str.replace(",", ".", regex=False),
                              errors="coerce")
for col in ["pessoas", "mortos", "feridos_graves", "feridos_leves", "veiculos"]:
    base[col] = pd.to_numeric(base[col], errors="coerce").fillna(0).astype(int)

# Colunas novas que facilitam a vida no Power BI
br = pd.to_numeric(base["br"], errors="coerce").astype("Int64")
base["rodovia"] = "BR-" + br.astype(str).str.zfill(3)
km10 = (base["km"] // 10 * 10).astype("Int64").astype(str)   # trechos de 10 km
base["trecho"] = base["rodovia"] + " km " + km10
base["com_morte"] = (base["mortos"] > 0).astype(int)
DIAS = ["segunda", "terça", "quarta", "quinta", "sexta", "sábado", "domingo"]
base["dia_semana"] = base["data"].dt.dayofweek.map(dict(enumerate(DIAS)))
base["dia_num"] = base["data"].dt.dayofweek + 1   # para ordenar no Power BI
for col in ["uf", "municipio", "causa_acidente", "tipo_acidente", "fase_dia",
            "condicao_metereologica"]:
    base[col] = base[col].str.strip()

# Coordenadas fora do Brasil viram vazias (há erros de digitação na base)
fora = (~base["latitude"].between(-34, 6) | ~base["longitude"].between(-74, -34)
        | (base["latitude"] == 0))
base.loc[fora, ["latitude", "longitude"]] = None

base = base.dropna(subset=["data"]).drop(columns=["data_inversa", "horario", "br"])
os.makedirs("saida", exist_ok=True)
base.to_csv("saida/acidentes.csv", index=False, encoding="utf-8")
inicio, fim = base["data"].min(), base["data"].max()
print(f"\nTotal: {len(base):,} acidentes | {base['mortos'].sum():,} mortos | "
      f"{inicio:%d/%m/%Y} a {fim:%d/%m/%Y}")
print(f"Sem coordenada válida: {base['latitude'].isna().mean():.1%}")
print("Salvo: saida/acidentes.csv")
