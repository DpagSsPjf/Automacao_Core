
import sqlite3
from pathlib import Path

CAMINHO_BANCO = Path("banco/core_saude.db")

conexao = sqlite3.connect(CAMINHO_BANCO, timeout=30)
cursor = conexao.cursor()

campos = [
    "Codigo da solicitacao",
    "Data da contestacao",
    "Data fim da contestação",
    "Prestador CNES",
    "Profissional da contestacao"
]

chave = ", ".join(f'"{campo}"' for campo in campos)

print("1. Identificando as extrações...", flush=True)

cursor.execute("""
    SELECT DISTINCT id_extracao
    FROM contestacoes
    ORDER BY id_extracao DESC
    LIMIT 2
""")

extracoes = [linha[0] for linha in cursor.fetchall()]

if len(extracoes) < 2:
    print("São necessárias duas extrações.")
    conexao.close()
    raise SystemExit

atual, anterior = extracoes

print(f"2. Extrações: {anterior} e {atual}", flush=True)

print("3. Criando índices...", flush=True)

cursor.execute("""
    CREATE INDEX IF NOT EXISTS idx_contestacoes_chave
    ON contestacoes (
        id_extracao,
        "Codigo da solicitacao",
        "Data da contestacao",
        "Data fim da contestação",
        "Prestador CNES",
        "Profissional da contestacao"
    )
""")

conexao.commit()

print("4. Comparando registros...", flush=True)

cursor.execute(f"""
    CREATE TEMP TABLE anterior AS
    SELECT {chave}
    FROM contestacoes
    WHERE id_extracao = ?
    GROUP BY {chave}
""", (anterior,))

cursor.execute(f"""
    CREATE TEMP TABLE atual AS
    SELECT {chave}
    FROM contestacoes
    WHERE id_extracao = ?
    GROUP BY {chave}
""", (atual,))

cursor.execute(f"""
    CREATE INDEX idx_temp_anterior
    ON anterior ({chave})
""")

cursor.execute(f"""
    CREATE INDEX idx_temp_atual
    ON atual ({chave})
""")

comparacao = " AND ".join(
    f'a."{campo}" IS b."{campo}"'
    for campo in campos
)

cursor.execute(f"""
    SELECT COUNT(*)
    FROM anterior a
    WHERE NOT EXISTS (
        SELECT 1 FROM atual b
        WHERE {comparacao}
    )
""")

removidas = cursor.fetchone()[0]

cursor.execute(f"""
    SELECT COUNT(*)
    FROM atual a
    WHERE NOT EXISTS (
        SELECT 1 FROM anterior b
        WHERE {comparacao}
    )
""")

novas = cursor.fetchone()[0]

cursor.execute("SELECT COUNT(*) FROM anterior")
total_anterior = cursor.fetchone()[0]

cursor.execute("SELECT COUNT(*) FROM atual")
total_atual = cursor.fetchone()[0]

print("\n=== RESULTADO ===")
print(f"Extração anterior: {anterior}")
print(f"Extração atual: {atual}")
print(f"Registros anteriores: {total_anterior}")
print(f"Registros atuais: {total_atual}")
print(f"Chaves que não aparecem mais: {removidas}")
print(f"Chaves novas: {novas}")

conexao.close()

print("\nComparação concluída!")
