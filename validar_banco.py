
import sqlite3
from pathlib import Path

CAMINHO_BANCO = (
    Path(__file__).resolve().parent
    / "banco"
    / "core_saude.db"
)

conexao = sqlite3.connect(CAMINHO_BANCO)
cursor = conexao.cursor()

# Quantidade de registros
cursor.execute("SELECT COUNT(*) FROM solicitacoes")
total = cursor.fetchone()[0]

# Quantidade de colunas
cursor.execute('PRAGMA table_info("solicitacoes")')
colunas = cursor.fetchall()

# Última extração
cursor.execute("""
    SELECT id, tipo_relatorio, nome_arquivo,
           quantidade_registros, status, data_extracao
    FROM historico_extracoes
    ORDER BY id DESC
    LIMIT 1
""")

extracao = cursor.fetchone()

print("\n===== VALIDAÇÃO DO BANCO =====")
print(f"Total de registros: {total}")
print(f"Total de colunas: {len(colunas)}")

print("\n===== ÚLTIMA EXTRAÇÃO =====")
print(extracao)

# Exibe algumas informações do primeiro registro
cursor.execute("""
    SELECT
        "Codigo da solicitacao",
        "Nome do paciente",
        "Municipio paciente",
        "Situação"
    FROM solicitacoes
    LIMIT 1
""")

registro = cursor.fetchone()

print("\n===== PRIMEIRO REGISTRO =====")
print(registro)

conexao.close()
