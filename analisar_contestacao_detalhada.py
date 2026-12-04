
import sqlite3
from pathlib import Path

CAMINHO_BANCO = Path("banco/core_saude.db")

CODIGO = "77e6f155-1575-4431-a92b-7a6fe1d2cbaf"

conexao = sqlite3.connect(CAMINHO_BANCO)
cursor = conexao.cursor()

campos = [
    "Data da contestacao",
    "Tempo em contestação",
    "Data fim da contestação",
    "Contestação aceita",
    "Justificativa da contestacao",
    "Profissional da contestacao",
    "CPF profissional da contestacao",
    "Prestador",
    "Prestador CNES",
    "Data do encaminhamento",
    "Status do encaminhamento",
    "Responsavel pelo encaminhamento",
    "Data e hora da avaliação mais recente",
    "Responsável pela avaliação mais recente"
]

colunas = ", ".join(f'"{campo}"' for campo in campos)

cursor.execute(f"""
    SELECT {colunas}
    FROM contestacoes
    WHERE id_extracao = (
        SELECT MAX(id_extracao)
        FROM contestacoes
    )
    AND "Codigo da solicitacao" = ?
""", (CODIGO,))

registros = cursor.fetchall()

print(f"\nTotal de linhas encontradas: {len(registros)}")

for numero, registro in enumerate(registros, start=1):
    print(f"\n========== REGISTRO {numero} ==========")

    for campo, valor in zip(campos, registro):
        print(f"{campo}: {valor}")

conexao.close()

print("\nAnálise concluída!")
