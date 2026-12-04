
import sqlite3
from pathlib import Path

CAMINHO_BANCO = Path("banco/core_saude.db")

conexao = sqlite3.connect(CAMINHO_BANCO)
cursor = conexao.cursor()

print("\n=== ANÁLISE DA ÚLTIMA EXTRAÇÃO ===\n")

# Identifica a extração mais recente
cursor.execute("""
    SELECT MAX(id_extracao)
    FROM contestacoes
""")

ultima_extracao = cursor.fetchone()[0]

print(f"Última extração identificada: {ultima_extracao}")

# Total de registros da última extração
cursor.execute("""
    SELECT COUNT(*)
    FROM contestacoes
    WHERE id_extracao = ?
""", (ultima_extracao,))

total = cursor.fetchone()[0]

# Solicitações diferentes na última extração
cursor.execute("""
    SELECT COUNT(DISTINCT "Codigo da solicitacao")
    FROM contestacoes
    WHERE id_extracao = ?
      AND "Codigo da solicitacao" IS NOT NULL
      AND TRIM("Codigo da solicitacao") <> ''
""", (ultima_extracao,))

solicitacoes = cursor.fetchone()[0]

# Solicitações com mais de uma linha na mesma extração
cursor.execute("""
    SELECT
        "Codigo da solicitacao",
        COUNT(*) AS quantidade
    FROM contestacoes
    WHERE id_extracao = ?
    GROUP BY "Codigo da solicitacao"
    HAVING COUNT(*) > 1
    ORDER BY quantidade DESC
    LIMIT 20
""", (ultima_extracao,))

repetidos = cursor.fetchall()

print(f"\nTotal de registros na última extração: {total}")
print(f"Solicitações diferentes: {solicitacoes}")

print("\nSolicitações com mais de uma linha na mesma extração:")

if repetidos:
    for codigo, quantidade in repetidos:
        print(f"Código: {codigo} | Registros: {quantidade}")
else:
    print("Nenhuma repetição encontrada.")

conexao.close()

print("\nAnálise concluída!")
