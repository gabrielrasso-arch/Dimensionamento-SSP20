import csv, io, os, requests

URL = os.environ["PLANILHA_CSV_URL"]
texto = requests.get(URL, timeout=30).text
linhas = list(csv.reader(io.StringIO(texto)))

def norm(s):
    return " ".join((s or "").replace("\n", " ").split()).upper()

# 1) Acha a linha do cabeçalho (a que contém "RUA")
cab_idx = None
for i, linha in enumerate(linhas):
    if any(norm(c) == "RUA" for c in linha):
        cab_idx = i
        break
if cab_idx is None:
    raise SystemExit("Cabeçalho RUA não encontrado no CSV")

cab = linhas[cab_idx]

def col(nome):
    for j, c in enumerate(cab):
        if norm(c) == nome:
            return j
    return None

# 2) Colunas da planta, encontradas pelo nome
colunas = [
    ("Rua", col("RUA")),
    ("Pesca", col("PESCA")),
    ("Ponteiro", col("PONTEIRO")),
    ("Guarda 1", col("GUARDA 1")),
    ("Guarda 2", col("GUARDA 2")),
    ("Guarda 3", col("GUARDA 3")),
    ("Guarda 4", col("GUARDA 4")),
    ("Guarda 5", col("GUARDA 5")),
]
print("Cabeçalho na linha", cab_idx + 1, "| colunas:", colunas)

if colunas[0][1] is None:
    raise SystemExit("Coluna RUA não encontrada")

def get(linha, j):
    if j is None or j >= len(linha):
        return "-"
    return linha[j].strip().replace("\n", " ") or "-"

# 3) Monta a tabela com as linhas que têm número de rua
titulos = [t for t, _ in colunas]
md = ["## Planta DM AM\n",
      "| " + " | ".join(titulos) + " |",
      "|" + "---|" * len(titulos)]

for linha in linhas[cab_idx + 1:]:
    rua = get(linha, colunas[0][1])
    if not rua.isdigit():
        continue
    md.append("| " + " | ".join(get(linha, j) for _, j in colunas) + " |")

md.append("\n_Atualizado automaticamente via Google Sheets._")

with open("README.md", "w", encoding="utf-8") as f:
    f.write("\n".join(md))
