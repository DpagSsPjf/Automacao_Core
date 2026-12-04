
import sqlite3
from pathlib import Path

CAMINHO_BANCO = Path("banco/core_saude.db")

conexao = sqlite3.connect(CAMINHO_BANCO)
cursor = conexao.cursor()

cursor.execute("DROP VIEW IF EXISTS vw_bloqueio_leitos_atual")

cursor.execute("""
    CREATE VIEW vw_bloqueio_leitos_atual AS
    SELECT *
    FROM (
        SELECT
            b.*,
            ROW_NUMBER() OVER (
                PARTITION BY
                    "Estabelecimento CNES",
                    "Data/hora do bloqueio",
                    "Tipo do leito",
                    "Perfil do leito",
                    "Faixa etária do leito",
                    "Responsavel pelo bloqueio"
                ORDER BY
                    id_extracao DESC,
                    _id DESC
            ) AS numero_versao
        FROM bloqueio_leitos b
    )
    WHERE numero_versao = 1
""")

conexao.commit()
conexao.close()

print("Visualização vw_bloqueio_leitos_atual criada com sucesso!")
