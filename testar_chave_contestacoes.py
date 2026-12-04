
import sqlite3
from pathlib import Path

CAMINHO_BANCO = Path("banco/core_saude.db")

conexao = sqlite3.connect(CAMINHO_BANCO)
cursor = conexao.cursor()

campos_chave = [
    "Codigo da solicitacao",
    "Data da contestacao",
    "Data fim da contestação",
    "Prestador CNES",
    "Profissional da contestacao"
]

campos_sql = ", ".join(f'"{campo}"' for campo in campos_chave)

print("\n=== TESTE DE IDENTIFICADOR DAS CONTESTAÇÕES ===\n")

cursor.execute(f"""
    SELECT COUNT(*)
    FROM (
        SELECT {campos_sql}
        FROM contestacoes
        WHERE id_extracao = (
            SELECT MAX(id_extracao)
            FROM contestacoes
        )
        GROUP BY {campos_sql}
    )
""")

total_chaves = cursor.fetchone()[0]

cursor.execute("""
    SELECT COUNT(*)
    FROM contestacoes
    WHERE id_extracao = (
        SELECT MAX(id_extracao)
        FROM contestacoes
    )
""")

total_registros = cursor.fetchone()[0]

print(f"Total de registros: {total_registros}")
print(f"Combinações distintas: {total_chaves}")

if total_registros == total_chaves:
    print("\nA combinação não apresentou colisões nesta extração.")
else:
    print("\nATENÇÃO: existem combinações repetidas.")

conexao.close()
