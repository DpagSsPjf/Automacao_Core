
import sqlite3
from pathlib import Path

CAMINHO_BANCO = Path("banco/core_saude.db")

print("1. Conectando ao banco...", flush=True)

conexao = sqlite3.connect(CAMINHO_BANCO, timeout=30)
cursor = conexao.cursor()

print("2. Criando visualização...", flush=True)

cursor.execute("""
    DROP VIEW IF EXISTS vw_contestacoes_atual
""")

cursor.execute("""
    CREATE VIEW vw_contestacoes_atual AS
    SELECT *
    FROM (
        SELECT
            c.*,
            ROW_NUMBER() OVER (
                PARTITION BY
                    "Codigo da solicitacao",
                    "Data da contestacao",
                    "Data fim da contestação",
                    "Prestador CNES",
                    "Profissional da contestacao"
                ORDER BY id_extracao DESC, _id DESC
            ) AS numero_versao
        FROM contestacoes c
    )
    WHERE numero_versao = 1
""")

conexao.commit()

print("3. Conferindo quantidade...", flush=True)

cursor.execute("""
    SELECT COUNT(*)
    FROM vw_contestacoes_atual
""")

total = cursor.fetchone()[0]

print("\nVISUALIZAÇÃO CRIADA COM SUCESSO!")
print(f"Total de contestações atuais: {total}")

conexao.close()
