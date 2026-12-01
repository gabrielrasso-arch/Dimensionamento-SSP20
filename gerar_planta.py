import csv, io, os, re, requests, unicodedata

URL = os.environ["PLANILHA_CSV_URL"]
resp = requests.get(URL, timeout=30)
print("Status HTTP:", resp.status_code, "| bytes:", len(resp.content))
texto = resp.content.decode("utf-8-sig", errors="replace")

print("===== INICIO DO CONTEUDO RECEBIDO =====")
print(texto[:400])
print("===== FIM DO TRECHO =====")

linhas = list(csv.reader(io.StringIO(texto)))
print("Total de linhas lidas:", len(linhas))

def norm(s):
    s = unicodedata.normalize("NFKD", s or "")
    s = "".join(ch for ch in s if not unicodedata.combining(ch))
    s = re.sub(r"[^A-Za-z0-9 ]+", " ", s)
    return " ".join(s.split()).upper()

cab_idx = None
for i, linha in enumerate(linhas):
    if any(norm(c) == "RUA" for c in linha):
        cab_idx = i
        break

if cab_idx is None:
    print("Primeiras 15 linhas lidas:")
    for linha in linhas[:15]:
        print([c for c in linha if c])
    raise SystemExit("Cabeçalho RUA não encontrado. Veja o trecho acima no log.")

cab = linhas[cab_idx]

def col(nome):
    for j, c in enumerate(cab):
        if norm(c) == nome:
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
