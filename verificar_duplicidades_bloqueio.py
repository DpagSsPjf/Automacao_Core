
import sqlite3
from pathlib import Path

CAMINHO_BANCO = Path("banco/core_saude.db")

conexao = sqlite3.connect(CAMINHO_BANCO)
cursor = conexao.cursor()

print("\n=== VERIFICAÇÃO DE BLOQUEIOS DE LEITOS ===\n")

# Total de registros
cursor.execute("""
    SELECT COUNT(*)
    FROM bloqueio_leitos
""")
total = cursor.fetchone()[0]

# Extrações existentes
cursor.execute("""
    SELECT
        id_extracao,
        COUNT(*)
    FROM bloqueio_leitos
    GROUP BY id_extracao
    ORDER BY id_extracao
""")

extracoes = cursor.fetchall()

print(f"Total de registros históricos: {total}")

print("\nRegistros por extração:")

for id_extracao, quantidade in extracoes:
    print(f"Extração {id_extracao}: {quantidade} registros")

# Identifica a extração mais recente
cursor.execute("""
    SELECT MAX(id_extracao)
    FROM bloqueio_leitos
""")

ultima_extracao = cursor.fetchone()[0]

print(f"\nÚltima extração: {ultima_extracao}")

cursor.execute("""
    SELECT COUNT(*)
    FROM bloqueio_leitos
    WHERE id_extracao = ?
""", (ultima_extracao,))

total_atual = cursor.fetchone()[0]

print(f"Total de bloqueios na última extração: {total_atual}")

# Verifica campos que podem ajudar a identificar cada bloqueio
cursor.execute("""
    SELECT
        COUNT(DISTINCT "Data/hora do bloqueio"),
        COUNT(DISTINCT "Estabelecimento CNES"),
        COUNT(DISTINCT "Perfil do leito"),
        COUNT(DISTINCT "Responsavel pelo bloqueio")
    FROM bloqueio_leitos
    WHERE id_extracao = ?
""", (ultima_extracao,))

resultado = cursor.fetchone()

print("\nDiversidade dos campos na última extração:")
print(f"Datas de bloqueio diferentes: {resultado[0]}")
print(f"Estabelecimentos diferentes: {resultado[1]}")
print(f"Perfis de leito diferentes: {resultado[2]}")
print(f"Responsáveis diferentes: {resultado[3]}")

conexao.close()

print("\nVerificação concluída!")
