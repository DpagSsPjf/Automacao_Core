
import sqlite3
from pathlib import Path

CAMINHO_BANCO = Path("banco/core_saude.db")

conexao = sqlite3.connect(CAMINHO_BANCO)
cursor = conexao.cursor()

print("\n=== VERIFICAÇÃO DE SOLICITAÇÕES ===\n")

# Total de registros importados
cursor.execute("""
    SELECT COUNT(*)
    FROM solicitacoes
""")
total = cursor.fetchone()[0]

# Total de códigos diferentes
cursor.execute("""
    SELECT COUNT(DISTINCT "Codigo da solicitacao")
    FROM solicitacoes
    WHERE "Codigo da solicitacao" IS NOT NULL
      AND TRIM("Codigo da solicitacao") <> ''
""")
total_unicos = cursor.fetchone()[0]

# Registros sem código
cursor.execute("""
    SELECT COUNT(*)
    FROM solicitacoes
    WHERE "Codigo da solicitacao" IS NULL
       OR TRIM("Codigo da solicitacao") = ''
""")
sem_codigo = cursor.fetchone()[0]

# Códigos repetidos dentro da mesma extração
cursor.execute("""
    SELECT
        id_extracao,
        "Codigo da solicitacao",
        COUNT(*) AS quantidade
    FROM solicitacoes
    WHERE "Codigo da solicitacao" IS NOT NULL
      AND TRIM("Codigo da solicitacao") <> ''
    GROUP BY id_extracao, "Codigo da solicitacao"
    HAVING COUNT(*) > 1
    ORDER BY quantidade DESC
    LIMIT 20
""")
duplicados = cursor.fetchall()

print(f"Total de registros no banco: {total}")
print(f"Total de códigos diferentes: {total_unicos}")
print(f"Registros sem código: {sem_codigo}")

print("\nCódigos repetidos dentro da mesma extração:")

if duplicados:
    for registro in duplicados:
        print(
            f"Extração: {registro[0]} | "
            f"Código: {registro[1]} | "
            f"Quantidade: {registro[2]}"
        )
else:
    print("Nenhum código repetido encontrado.")

conexao.close()

print("\nVerificação concluída!")
