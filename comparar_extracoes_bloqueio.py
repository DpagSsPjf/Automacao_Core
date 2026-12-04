
import sqlite3
from pathlib import Path

CAMINHO_BANCO = Path("banco/core_saude.db")

conexao = sqlite3.connect(CAMINHO_BANCO, timeout=30)
cursor = conexao.cursor()

campos = [
    "Estabelecimento CNES",
    "Data/hora do bloqueio",
    "Tipo do leito",
    "Perfil do leito",
    "Faixa etária do leito",
    "Responsavel pelo bloqueio"
]

chave = ", ".join(f'"{campo}"' for campo in campos)

print("1. Identificando as extrações...", flush=True)

cursor.execute("""
    SELECT DISTINCT id_extracao
    FROM bloqueio_leitos
    ORDER BY id_extracao DESC
    LIMIT 2
""")

extracoes = [linha[0] for linha in cursor.fetchall()]

if len(extracoes) < 2:
    print("São necessárias pelo menos duas extrações.")
    conexao.close()
    raise SystemExit

atual, anterior = extracoes

print(f"2. Extrações: {anterior} e {atual}", flush=True)

print("3. Criando índice...", flush=True)

cursor.execute("""
    CREATE INDEX IF NOT EXISTS idx_bloqueio_chave
    ON bloqueio_leitos (
        id_extracao,
        "Estabelecimento CNES",
        "Data/hora do bloqueio",
        "Tipo do leito",
        "Perfil do leito",
        "Faixa etária do leito",
        "Responsavel pelo bloqueio"
    )
""")

conexao.commit()

print("4. Preparando comparação...", flush=True)

cursor.execute(f"""
    CREATE TEMP TABLE bloqueios_anterior AS
    SELECT {chave}
    FROM bloqueio_leitos
    WHERE id_extracao = ?
    GROUP BY {chave}
""", (anterior,))

cursor.execute(f"""
    CREATE TEMP TABLE bloqueios_atual AS
    SELECT {chave}
    FROM bloqueio_leitos
    WHERE id_extracao = ?
    GROUP BY {chave}
""", (atual,))

campos_indice = ", ".join(f'"{campo}"' for campo in campos)

cursor.execute(f"""
    CREATE INDEX idx_bloqueios_anterior
    ON bloqueios_anterior ({campos_indice})
""")

cursor.execute(f"""
    CREATE INDEX idx_bloqueios_atual
    ON bloqueios_atual ({campos_indice})
""")

comparacao = " AND ".join(
    f'a."{campo}" IS b."{campo}"'
    for campo in campos
)

print("5. Comparando registros...", flush=True)

cursor.execute(f"""
    SELECT COUNT(*)
    FROM bloqueios_anterior a
    WHERE NOT EXISTS (
        SELECT 1
        FROM bloqueios_atual b
        WHERE {comparacao}
    )
""")

removidos = cursor.fetchone()[0]

cursor.execute(f"""
    SELECT COUNT(*)
    FROM bloqueios_atual a
    WHERE NOT EXISTS (
        SELECT 1
        FROM bloqueios_anterior b
        WHERE {comparacao}
    )
""")

novos = cursor.fetchone()[0]

cursor.execute("SELECT COUNT(*) FROM bloqueios_anterior")
total_anterior = cursor.fetchone()[0]

cursor.execute("SELECT COUNT(*) FROM bloqueios_atual")
total_atual = cursor.fetchone()[0]

print("\n=== RESULTADO DA COMPARAÇÃO ===")
print(f"Extração anterior: {anterior}")
print(f"Extração atual: {atual}")
print(f"Bloqueios anteriores: {total_anterior}")
print(f"Bloqueios atuais: {total_atual}")
print(f"Bloqueios que não aparecem mais: {removidos}")
print(f"Bloqueios novos: {novos}")

conexao.close()

print("\nComparação concluída!")

