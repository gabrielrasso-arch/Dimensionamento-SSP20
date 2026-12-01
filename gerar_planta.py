import csv, io, os, re, requests, unicodedata

URL = os.environ["PLANILHA_CSV_URL"]
resp = requests.get(URL, timeout=30)
resp.encoding = "utf-8"
texto = resp.content.decode("utf-8-sig", errors="replace")
linhas = list(csv.reader(io.StringIO(texto)))

def norm(s):
    s = unicodedata.normalize("NFKD", s or "")
    s = "".join(ch for ch in s if not unicodedata.combining(ch))
    s = re.sub(r"[^A-Za-z0-9 ]+", " ", s)
    return " ".join(s.split()).upper()

# Diagnóstico: mostra as linhas que contêm "RUA" (aparece no log)
for i, linha in enumerate(linhas):
    if any("RUA" in norm(c).split() for c in linha):
        print("Linha com RUA:", i + 1, [c for c in linha if c])

# 1) Acha a linha do cabeçalho (a que tem uma célula "RUA")
cab_idx = None
for i, linha in enumerate(linhas):
    if any("RUA" in norm(c).split() for c in linha):
        cab_idx = i
        break
if cab_idx is None:
    raise SystemExit("Cabeçalho RUA não encontrado. Veja as linhas do CSV no log acima.")

cab = linhas[cab_idx]

def col(nome):
    for j, c in enumerate(cab):
        if nome in norm(c).split() or norm(c) == nome:
            return j
    return None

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

def get(linha, j):
    if j is None or j >= len(linha):
        return "-"
    return linha[j].strip().replace("\n", " ") or "-"

titulos = [t for t, _ in colunas]
md = ["## Planta DM AM\n",
      "| " + " | ".join(titulos) + " |",
      "|" + "---|" * len(titulos)]

for linha in linhas[cab_idx + 1:]:
    rua = get(linha, colunas[0][1]).strip()
    if not rua.isdigit():
        continue
    md.append("| " + " | ".join(get(linha, j) for _, j in colunas) + " |")

md.append("\n_Atualizado automaticamente via Google Sheets._")

with open("README.md", "w", encoding="utf-8") as f:
    f.write("\n".join(md))
