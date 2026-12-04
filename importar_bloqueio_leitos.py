
import sqlite3
from pathlib import Path
from datetime import datetime, date
from openpyxl import load_workbook


# ==========================================
# CONFIGURAÇÕES
# ==========================================

PASTA_PROJETO = Path(__file__).resolve().parent

PASTA_EXCEL = (
    PASTA_PROJETO / "downloads" / "bloqueio_leitos"
)

CAMINHO_BANCO = (
    PASTA_PROJETO / "banco" / "core_saude.db"
)

TABELA = "bloqueio_leitos"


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
# LOCALIZAR ARQUIVO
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
            "downloads/bloqueio_leitos."
        )

    return max(
        arquivos,
        key=lambda arquivo: arquivo.stat().st_mtime
    )


# ==========================================
# VALIDAR CABEÇALHOS
# ==========================================

def validar_cabecalhos(cabecalhos):

    if not cabecalhos:
        raise ValueError("A planilha não possui cabeçalhos.")

    if any(
        cabecalho is None or str(cabecalho).strip() == ""
        for cabecalho in cabecalhos
    ):
        raise ValueError("Existe uma coluna sem nome no Excel.")

    nomes = [str(c).casefold() for c in cabecalhos]

    if len(nomes) != len(set(nomes)):
        raise ValueError(
            "Existem cabeçalhos duplicados no Excel."
        )

    reservadas = {
        "_id",
        "id_extracao",
        "linha_arquivo"
    }

    if any(nome.casefold() in reservadas for nome in cabecalhos):
        raise ValueError(
            "Um cabeçalho utiliza um nome reservado pelo sistema."
        )


# ==========================================
# PREPARAR COLUNAS DO BANCO
# ==========================================

def preparar_colunas(conexao, cabecalhos):

    cursor = conexao.cursor()

    cursor.execute(
        f'PRAGMA table_info("{TABELA}")'
    )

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
# IMPORTAR EXCEL
# ==========================================

def importar_excel():

    conexao = None
    planilha = None
    id_extracao = None

    try:

        arquivo = localizar_arquivo()

        print(f"\nArquivo selecionado: {arquivo.name}")

        planilha = load_workbook(
            arquivo,
            read_only=True,
            data_only=True
        )

        aba = planilha.active

        primeira_linha = next(
            aba.iter_rows(
                min_row=1,
                max_row=1,
                values_only=True
            ),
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

        # Prepara as colunas
        preparar_colunas(conexao, cabecalhos)

        # Registra a extração
        data_extracao = datetime.now().strftime(
            "%Y-%m-%d %H:%M:%S"
        )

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
            arquivo.stem,
            arquivo.name,
            data_extracao,
            0,
            "Em andamento",
            "Importação iniciada."
        ))

        id_extracao = cursor.lastrowid

        # Salva o início para preservar o histórico em caso de erro
        conexao.commit()

        # Prepara os campos do INSERT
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

        # Percorre as linhas do Excel
        for numero_linha, linha in enumerate(
            aba.iter_rows(min_row=2, values_only=True),
            start=2
        ):

            valores = [
                tratar_valor(
                    linha[i] if i < len(linha) else None
                )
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

    except Exception as erro:

        if conexao:

            conexao.rollback()

            if id_extracao is not None:

                conexao.execute("""
                    UPDATE historico_extracoes
                    SET status = ?,
                        observacao = ?
                    WHERE id = ?
                """, (
                    "Erro",
                    str(erro),
                    id_extracao
                ))

                conexao.commit()

        print("\nERRO NA IMPORTAÇÃO:")
        print(erro)

    finally:

        if planilha:
            planilha.close()

        if conexao:
            conexao.close()


# ==========================================
# EXECUÇÃO
# ==========================================

if __name__ == "__main__":
    importar_excel()
