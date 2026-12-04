
import sqlite3
from pathlib import Path

# Caminhos do projeto
PASTA_PROJETO = Path(__file__).resolve().parent
PASTA_BANCO = PASTA_PROJETO / "banco"

PASTA_BANCO.mkdir(exist_ok=True)

CAMINHO_BANCO = PASTA_BANCO / "core_saude.db"

# Relatórios que serão armazenados
RELATORIOS = [
    "solicitacoes",
    "contestacoes",
    "bloqueio_leitos"
]


def conectar_banco():
    conexao = sqlite3.connect(CAMINHO_BANCO)
    conexao.execute("PRAGMA foreign_keys = ON")
    return conexao


def criar_historico(conexao):
    conexao.execute("""
        CREATE TABLE IF NOT EXISTS historico_extracoes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            tipo_relatorio TEXT NOT NULL,
            nome_extracao TEXT,
            nome_arquivo TEXT,
            data_extracao TEXT NOT NULL,
            quantidade_registros INTEGER DEFAULT 0,
            status TEXT NOT NULL,
            observacao TEXT
        )
    """)


def criar_tabelas_relatorios(conexao):

    for tabela in RELATORIOS:

        conexao.execute(f"""
            CREATE TABLE IF NOT EXISTS "{tabela}" (
                _id INTEGER PRIMARY KEY AUTOINCREMENT,
                id_extracao INTEGER NOT NULL,
                linha_arquivo INTEGER,
                FOREIGN KEY (id_extracao)
                    REFERENCES historico_extracoes(id)
            )
        """)

        print(f"Tabela preparada: {tabela}")


def criar_banco():

    conexao = conectar_banco()

    try:
        criar_historico(conexao)
        criar_tabelas_relatorios(conexao)

        conexao.commit()

        print("\nEstrutura do banco criada com sucesso!")
        print(f"Banco: {CAMINHO_BANCO}")

    except Exception as erro:
        conexao.rollback()
        print(f"Erro ao criar banco: {erro}")

    finally:
        conexao.close()


if __name__ == "__main__":
    criar_banco()

