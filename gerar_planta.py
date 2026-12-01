import csv, io, os, requests

URL = os.environ["PLANILHA_CSV_URL"]
texto = requests.get(URL, timeout=30).text
linhas = list(csv.reader(io.StringIO(texto)))

def celula(linha, coluna):
    """coluna: letra do Sheets (ex: 'H'). Converte para índice."""
    idx = 0
    for c in coluna:
        idx = idx * 26 + (ord(c.upper()) - 64)
    idx -= 1
    try:
        return linhas[linha - 1][idx].strip() or "-"
    except IndexError:
        return "-"

# Exemplo: bloco DIRETO (ruas 1 a 12, colunas P a Y)
# Ajuste linhas/colunas conforme a sua planilha
cabecalho = ["Rua", "Pesca", "Ponteiro", "Guarda 1", "Guarda 2"]
colunas = {"Pesca": "S", "Ponteiro": "T", "Guarda 1": "U", "Guarda 2": "V"}

md = []
md.append("## Planta DM AM\n")
md.append("| " + " | ".join(cabecalho) + " |")
md.append("|" + "---|" * len(cabecalho))

for linha in range(3, 15):            # linhas 3 a 14 da planilha (ruas 12 a 1)
    rua = celula(linha, "P")
    valores = [celula(linha, colunas[c]) for c in cabecalho[1:]]
    md.append(f"| {rua} | " + " | ".join(valores) + " |")

md.append("\n_Atualizado automaticamente via Google Sheets._")

with open("README.md", "w", encoding="utf-8") as f:
    f.write("\n".join(md))
