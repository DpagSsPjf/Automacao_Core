
import sqlite3
import pandas as pd

# Caminho do banco de dados
CAMINHO_BANCO = (
    r"C:\Users\PJF\Desktop\AUTOMACAO_CORE\banco\core_saude.db"
)

conexao = sqlite3.connect(CAMINHO_BANCO)

try:
    solicitacoes = pd.read_sql_query(
        "SELECT * FROM vw_solicitacoes_atual",
        conexao
    )

    contestacoes = pd.read_sql_query(
        "SELECT * FROM vw_contestacoes_atual",
        conexao
    )

    bloqueio_leitos = pd.read_sql_query(
        "SELECT * FROM vw_bloqueio_leitos_atual",
        conexao
    )

finally:
    conexao.close()

print("=== CONSULTA POWER BI ===")
print(f"Solicitações: {len(solicitacoes)}")
print(f"Contestações: {len(contestacoes)}")
print(f"Bloqueio de Leitos: {len(bloqueio_leitos)}")
print("Consulta concluída!")

