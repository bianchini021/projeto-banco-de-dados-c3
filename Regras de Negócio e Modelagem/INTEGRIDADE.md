python3 - <<'PY'
from pathlib import Path

p = Path("Regras de Negócio e Modelagem/INTEGRIDADE.md")
texto = p.read_text(encoding="utf-8")

alteracoes = {
    "No Oracle, os identificadores":
    "No PostgreSQL e no Oracle, os identificadores",

    "O schema Oracle declara":
    "Os schemas PostgreSQL e Oracle declaram",

    "Ler as quatro tabelas Oracle":
    "Ler as quatro tabelas PostgreSQL ou Oracle",

    "nomes das tabelas Oracle":
    "nomes das tabelas relacionais",

    "O schema Oracle adapta a estrutura da C2, originalmente PostgreSQL. Ele cria tabelas, mas não transfere os dados antigos do PostgreSQL para o Oracle.":
    "A C2 utiliza PostgreSQL. A C3 suporta a migração pelo PostgreSQL e pelo Oracle. Ambas as origens foram validadas na VM da disciplina."
}

for antigo, novo in alteracoes.items():
    texto = texto.replace(antigo, novo)

p.write_text(texto, encoding="utf-8")
print("Documentacao atualizada.")
PY