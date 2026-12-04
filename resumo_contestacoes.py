
import sqlite3
from pathlib import Path

CAMINHO_BANCO = Path("banco/core_saude.db")

CODIGO = "77e6f155-1575-4431-a92b-7a6fe1d2cbaf"

conexao = sqlite3.connect(CAMINHO_BANCO)
cursor = conexao.cursor()

cursor.execute("""
    SELECT
        COUNT(*) AS total,
        COUNT(DISTINCT "Data da contestacao") AS datas_contestacao,
        COUNT(DISTINCT "Data fim da contestação") AS datas_fim,
        COUNT(DISTINCT "Justificativa da contestacao") AS justificativas,
        COUNT(DISTINCT "Profissional da contestacao") AS profissionais,
        COUNT(DISTINCT "Prestador CNES") AS prestadores,
        COUNT(DISTINCT "Contestação aceita") AS situacoes
    FROM contestacoes
    WHERE id_extracao = (
        SELECT MAX(id_extracao)
        FROM contestacoes
    )
    AND "Codigo da solicitacao" = ?
""", (CODIGO,))

resultado = cursor.fetchone()

campos = [
    "Total de linhas",
    "Datas de contestação diferentes",
    "Datas de encerramento diferentes",
    "Justificativas diferentes",
    "Profissionais diferentes",
    "Prestadores diferentes",
    "Situações de aceite diferentes"
]

print("\n=== RESUMO DA SOLICITAÇÃO ===\n")

for campo, valor in zip(campos, resultado):
    print(f"{campo}: {valor}")

# Verifica linhas completamente iguais nos campos originais
cursor.execute("PRAGMA table_info(contestacoes)")
colunas = [
    coluna[1]
    for coluna in cursor.fetchall()
    if coluna[1] not in ("_id", "id_extracao", "linha_arquivo")
]

campos_sql = ", ".join(f'"{campo}"' for campo in colunas)

cursor.execute(f"""
    SELECT COUNT(*)
    FROM (
        SELECT {campos_sql}
        FROM contestacoes
        WHERE id_extracao = (
            SELECT MAX(id_extracao)
            FROM contestacoes
        )
        AND "Codigo da solicitacao" = ?
        GROUP BY {campos_sql}
    )
""", (CODIGO,))

linhas_distintas = cursor.fetchone()[0]

print(f"\nLinhas distintas considerando todos os campos: {linhas_distintas}")
print(f"Linhas repetidas integralmente: {resultado[0] - linhas_distintas}")

conexao.close()

print("\nAnálise concluída!")
