
import sqlite3
from pathlib import Path
from datetime import datetime, date
from openpyxl import load_workbook


# ==========================================
# CONFIGURAÇÕES
# ==========================================

PASTA_PROJETO = Path(__file__).resolve().parent

PASTA_EXCEL = PASTA_PROJETO / "downloads" / "solicitacoes"

CAMINHO_BANCO = (
    PASTA_PROJETO / "banco" / "core_saude.db"
)

TABELA = "solicitacoes"


# ==========================================
# TRATAMENTO DOS VALORES
# ==========================================

def tratar_valor(valor):

    if valor is None:
        return None

    if isinstance(valor, (datetime, date)):
        return valor.strftime("%d/%m/%Y %H:%M:%S")

    if isinstance(valor, float) and valor.is_integer():
        return str(int(valor))

    texto = str(valor).strip()

    if texto == "" or texto.lower() == "<br>":
        return None

    return texto


# ==========================================
# LOCALIZAR ARQUIVO EXCEL
# ==========================================

def localizar_arquivo():

    arquivos = [
        arquivo
        for arquivo in PASTA_EXCEL.glob("*.xlsx")
        if not arquivo.name.startswith("~$")
    ]

    if not arquivos:
        raise FileNotFoundError(
            "Nenhum arquivo Excel encontrado na pasta "
            "downloads/solicitacoes."
        )

    # Seleciona o arquivo modificado mais recentemente
    return max(arquivos, key=lambda arquivo: arquivo.stat().st_mtime)


# ==========================================
# VALIDAR CABEÇALHOS
# ==========================================

def validar_cabecalhos(cabecalhos):

    if not cabecalhos:
        raise ValueError("A planilha não possui cabeçalhos.")

    if any(cabecalho is None or str(cabecalho).strip() == ""
           for cabecalho in cabecalhos):
        raise ValueError("Existe uma coluna sem nome no Excel.")

    nomes = [str(c).casefold() for c in cabecalhos]

    if len(nomes) != len(set(nomes)):
        raise ValueError(
            "Existem cabeçalhos duplicados no Excel. "
            "Verifique os nomes das colunas."
        )

    colunas_reservadas = {
        "_id", "id_extracao", "linha_arquivo"
    }

    if any(nome.casefold() in colunas_reservadas for nome in cabecalhos):
        raise ValueError(
            "Um cabeçalho utiliza um nome reservado pelo sistema."
        )


# ==========================================
# CRIAR NOVAS COLUNAS AUTOMATICAMENTE
# ==========================================

def preparar_colunas(conexao, cabecalhos):

    cursor = conexao.cursor()

    cursor.execute(f'PRAGMA table_info("{TABELA}")')

    colunas_existentes = {
        coluna[1].casefold()
        for coluna in cursor.fetchall()
    }

    for cabecalho in cabecalhos:

        if cabecalho.casefold() not in colunas_existentes:

            nome_seguro = cabecalho.replace('"', '""')

            cursor.execute(
                f'ALTER TABLE "{TABELA}" '
                f'ADD COLUMN "{nome_seguro}" TEXT'
            )

            print(f"Nova coluna criada: {cabecalho}")


# ==========================================
# IMPORTAR DADOS
# ==========================================

def importar_excel():

    conexao = None

    try:

        arquivo = localizar_arquivo()

        print(f"\nArquivo selecionado: {arquivo.name}")

        # Abre o Excel
        planilha = load_workbook(
            arquivo,
            read_only=True,
            data_only=True
        )

        aba = planilha.active

        # Primeira linha contém os cabeçalhos
        primeira_linha = next(
            aba.iter_rows(min_row=1, max_row=1, values_only=True),
            None
        )

        if primeira_linha is None:
            raise ValueError("A planilha está vazia.")

        cabecalhos = [
            str(valor) if valor is not None else ""
            for valor in primeira_linha
        ]

        validar_cabecalhos(cabecalhos)

        conexao = sqlite3.connect(CAMINHO_BANCO)
        conexao.execute("PRAGMA foreign_keys = ON")

        cursor = conexao.cursor()

        # Prepara as colunas conforme o Excel
        preparar_colunas(conexao, cabecalhos)

        # Registra a extração
        data_extracao = datetime.now().strftime(
            "%Y-%m-%d %H:%M:%S"
        )

        nome_extracao = arquivo.stem

        cursor.execute("""
            INSERT INTO historico_extracoes (
                tipo_relatorio,
                nome_extracao,
                nome_arquivo,
                data_extracao,
                quantidade_registros,
                status,
                observacao
            )
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            TABELA,
            nome_extracao,
            arquivo.name,
            data_extracao,
            0,
            "Em andamento",
            "Importação iniciada."
        ))

        id_extracao = cursor.lastrowid

        # Prepara os nomes das colunas para o INSERT
        colunas_sql = [
            '"id_extracao"',
            '"linha_arquivo"'
        ]

        for cabecalho in cabecalhos:
            nome_seguro = cabecalho.replace('"', '""')
            colunas_sql.append(f'"{nome_seguro}"')

        marcadores = ", ".join(
            ["?"] * len(colunas_sql)
        )

        comando = (
            f'INSERT INTO "{TABELA}" '
            f'({", ".join(colunas_sql)}) '
            f'VALUES ({marcadores})'
        )

        quantidade = 0

        # Importa cada linha do Excel
        for numero_linha, linha in enumerate(
            aba.iter_rows(min_row=2, values_only=True),
            start=2
        ):

            valores = [
                tratar_valor(linha[i] if i < len(linha) else None)
                for i in range(len(cabecalhos))
            ]

            # Ignora linhas completamente vazias
            if all(valor is None for valor in valores):
                continue

            dados = [
                id_extracao,
                numero_linha
            ] + valores

            cursor.execute(comando, dados)

            quantidade += 1

        # Atualiza o histórico
        cursor.execute("""
            UPDATE historico_extracoes
            SET quantidade_registros = ?,
                status = ?,
                observacao = ?
            WHERE id = ?
        """, (
            quantidade,
            "Concluído",
            "Importação realizada com sucesso.",
            id_extracao
        ))

        conexao.commit()

        print("\nIMPORTAÇÃO CONCLUÍDA!")
        print(f"Relatório: {TABELA}")
        print(f"Registros importados: {quantidade}")
        print(f"ID da extração: {id_extracao}")

        planilha.close()

    except Exception as erro:

        if conexao:
            conexao.rollback()

        print("\nERRO NA IMPORTAÇÃO:")
        print(erro)

    finally:

        if conexao:
            conexao.close()


# ==========================================
# EXECUÇÃO
# ==========================================

if __name__ == "__main__":
    importar_excel()
