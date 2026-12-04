
import sqlite3
from pathlib import Path

CAMINHO_BANCO = Path("banco/core_saude.db")

conexao = sqlite3.connect(CAMINHO_BANCO)
cursor = conexao.cursor()

relatorios = [
    ("Solicitações", "solicitacoes", "vw_solicitacoes_atual"),
    ("Contestações", "contestacoes", "vw_contestacoes_atual"),
    ("Bloqueio de Leitos", "bloqueio_leitos", "vw_bloqueio_leitos_atual")
]

print("\n=== VALIDAÇÃO DAS VISUALIZAÇÕES ===")

for nome, tabela, view in relatorios:

    cursor.execute(f"""
        SELECT MAX(id_extracao)
        FROM {tabela}
    """)

    ultima_extracao = cursor.fetchone()[0]

    cursor.execute(f"""
        SELECT COUNT(*)
        FROM {tabela}
        WHERE id_extracao = ?
    """, (ultima_extracao,))

    registros_ultima_extracao = cursor.fetchone()[0]

    cursor.execute(f"""
        SELECT COUNT(*)
        FROM {view}
    """)

    registros_view = cursor.fetchone()[0]

    print(f"\n--- {nome} ---")
    print(f"Última extração: {ultima_extracao}")
    print(f"Registros na última extração: {registros_ultima_extracao}")
    print(f"Registros na visualização atual: {registros_view}")

    diferenca = registros_ultima_extracao - registros_view

    print(f"Diferença: {diferenca}")

conexao.close()

print("\nValidação concluída!")
