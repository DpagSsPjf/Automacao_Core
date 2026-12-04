
import sqlite3
from pathlib import Path

CAMINHO_BANCO = Path("banco/core_saude.db")

conexao = sqlite3.connect(CAMINHO_BANCO)
cursor = conexao.cursor()

cursor.execute("""
    SELECT MAX(id_extracao)
    FROM bloqueio_leitos
""")

ultima_extracao = cursor.fetchone()[0]

print("\n=== ANÁLISE DA IDENTIFICAÇÃO DOS BLOQUEIOS ===")
print(f"Última extração: {ultima_extracao}")

# Campos candidatos para identificação
campos = [
    "Estabelecimento CNES",
    "Data/hora do bloqueio",
    "Tipo do leito",
    "Perfil do leito",
    "Faixa etária do leito",
    "Responsavel pelo bloqueio"
]

campos_sql = ", ".join(f'"{campo}"' for campo in campos)

# Verifica quantidade de combinações distintas
cursor.execute(f"""
    SELECT COUNT(*)
    FROM (
        SELECT {campos_sql}
        FROM bloqueio_leitos
        WHERE id_extracao = ?
        GROUP BY {campos_sql}
    )
""", (ultima_extracao,))

combinacoes = cursor.fetchone()[0]

cursor.execute("""
    SELECT COUNT(*)
    FROM bloqueio_leitos
    WHERE id_extracao = ?
""", (ultima_extracao,))

total = cursor.fetchone()[0]

print("\n=== CHAVE COMPOSTA CANDIDATA ===")
print(f"Total de registros: {total}")
print(f"Combinações distintas: {combinacoes}")
print(f"Combinações repetidas: {total - combinacoes}")

# Verifica datas/horários repetidos
cursor.execute("""
    SELECT
        "Data/hora do bloqueio",
        COUNT(*) AS quantidade
    FROM bloqueio_leitos
    WHERE id_extracao = ?
    GROUP BY "Data/hora do bloqueio"
    HAVING COUNT(*) > 1
    ORDER BY quantidade DESC
    LIMIT 10
""", (ultima_extracao,))

repetidos = cursor.fetchall()

print("\n=== DATAS/HORÁRIOS REPETIDOS ===")

for data, quantidade in repetidos:
    print(f"{data}: {quantidade} registros")

# Verifica linhas completamente iguais
cursor.execute("PRAGMA table_info(bloqueio_leitos)")

colunas = [
    linha[1]
    for linha in cursor.fetchall()
    if linha[1] not in ("_id", "id_extracao", "linha_arquivo")
]

todos_campos = ", ".join(f'"{campo}"' for campo in colunas)

cursor.execute(f"""
    SELECT COUNT(*)
    FROM (
        SELECT {todos_campos}
        FROM bloqueio_leitos
        WHERE id_extracao = ?
        GROUP BY {todos_campos}
    )
""", (ultima_extracao,))

linhas_distintas = cursor.fetchone()[0]

print("\n=== DUPLICIDADES INTEGRAIS ===")
print(f"Linhas distintas: {linhas_distintas}")
print(f"Linhas repetidas integralmente: {total - linhas_distintas}")

conexao.close()

print("\nAnálise concluída!")
