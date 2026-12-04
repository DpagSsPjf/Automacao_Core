
import sqlite3
from pathlib import Path
import time

CAMINHO_BANCO = Path("banco/core_saude.db")

inicio = time.time()

print("1. Conectando ao banco...", flush=True)

conexao = sqlite3.connect(
    CAMINHO_BANCO,
    timeout=30
)

cursor = conexao.cursor()

print("2. Criando índice para acelerar a consulta...", flush=True)

cursor.execute("""
    CREATE INDEX IF NOT EXISTS idx_solicitacoes_codigo_extracao
    ON solicitacoes ("Codigo da solicitacao", id_extracao)
""")

conexao.commit()

print("3. Criando visualização...", flush=True)

cursor.execute("""
    DROP VIEW IF EXISTS vw_solicitacoes_atual
""")

cursor.execute("""
    CREATE VIEW vw_solicitacoes_atual AS
    SELECT s.*
    FROM solicitacoes s
    WHERE s.id_extracao = (
        SELECT MAX(s2.id_extracao)
        FROM solicitacoes s2
        WHERE s2."Codigo da solicitacao" =
              s."Codigo da solicitacao"
    )
    AND s."Codigo da solicitacao" IS NOT NULL
    AND TRIM(s."Codigo da solicitacao") <> ''
""")

conexao.commit()

print("4. Conferindo quantidade de registros...", flush=True)

cursor.execute("""
    SELECT COUNT(*)
    FROM vw_solicitacoes_atual
""")

total = cursor.fetchone()[0]

print("\nVISUALIZAÇÃO CRIADA COM SUCESSO!")
print(f"Total de solicitações atuais: {total}")
print(f"Tempo de execução: {time.time() - inicio:.2f} segundos")

conexao.close()
