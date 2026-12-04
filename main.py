
import sqlite3
import subprocess
import sys
from pathlib import Path


# ==========================================
# CONFIGURAÇÕES
# ==========================================

PASTA_PROJETO = Path(__file__).resolve().parent

CAMINHO_BANCO = (
    PASTA_PROJETO / "banco" / "core_saude.db"
)

# Ordem de execução dos relatórios
IMPORTADORES = [
    ("solicitacoes", "importar_solicitacoes.py"),
    ("contestacoes", "importar_contestacoes.py"),
    ("bloqueio_leitos", "importar_bloqueio_leitos.py")
]


# ==========================================
# CONSULTAR ÚLTIMA EXTRAÇÃO
# ==========================================

def consultar_ultima_extracao(tipo_relatorio):

    conexao = sqlite3.connect(CAMINHO_BANCO)
    cursor = conexao.cursor()

    cursor.execute("""
        SELECT id, status, quantidade_registros, observacao
        FROM historico_extracoes
        WHERE tipo_relatorio = ?
        ORDER BY id DESC
        LIMIT 1
    """, (tipo_relatorio,))

    resultado = cursor.fetchone()

    conexao.close()

    return resultado


# ==========================================
# IDENTIFICAR ÚLTIMO ID ANTES DA EXECUÇÃO
# ==========================================

def consultar_ultimo_id(tipo_relatorio):

    conexao = sqlite3.connect(CAMINHO_BANCO)
    cursor = conexao.cursor()

    cursor.execute("""
        SELECT COALESCE(MAX(id), 0)
        FROM historico_extracoes
        WHERE tipo_relatorio = ?
    """, (tipo_relatorio,))

    resultado = cursor.fetchone()[0]

    conexao.close()

    return resultado


# ==========================================
# EXECUTAR IMPORTADORES
# ==========================================

def executar_importador(tipo_relatorio, nome_script):

    print("\n" + "=" * 55)
    print(f"INICIANDO: {tipo_relatorio.upper()}")
    print("=" * 55)

    caminho_script = PASTA_PROJETO / nome_script

    if not caminho_script.exists():
        print(f"ERRO: Script não encontrado: {nome_script}")
        return {
            "relatorio": tipo_relatorio,
            "status": "Erro",
            "registros": 0
        }

    # Guarda o último ID antes da importação
    ultimo_id = consultar_ultimo_id(tipo_relatorio)

    # Executa o script utilizando o mesmo Python
    processo = subprocess.run(
        [sys.executable, str(caminho_script)],
        cwd=PASTA_PROJETO
    )

    # Consulta o resultado registrado no banco
    resultado = consultar_ultima_extracao(tipo_relatorio)

    if resultado is None:
        status = "Erro"
        registros = 0

    else:
        id_extracao, status_banco, registros, observacao = resultado

        # Confirma se houve uma nova extração
        if id_extracao <= ultimo_id:
            status = "Erro"
            registros = 0

        elif processo.returncode != 0:
            status = "Erro"

        elif status_banco != "Concluído":
            status = "Erro"

        else:
            status = "Concluído"

        if status == "Erro":
            print(f"Detalhes: {observacao}")

    print(f"\nResultado: {status}")
    print(f"Registros: {registros}")

    return {
        "relatorio": tipo_relatorio,
        "status": status,
        "registros": registros
    }


# ==========================================
# EXECUÇÃO PRINCIPAL
# ==========================================

def main():

    print("\nAUTOMAÇÃO DE RELATÓRIOS - CORE")
    print("Iniciando processamento dos três relatórios.")

    resultados = []

    for tipo_relatorio, nome_script in IMPORTADORES:

        resultado = executar_importador(
            tipo_relatorio,
            nome_script
        )

        resultados.append(resultado)

    # Resumo final
    print("\n")
    print("=" * 55)
    print("RESUMO DA EXECUÇÃO")
    print("=" * 55)

    total_registros = 0
    erros = 0

    for resultado in resultados:

        print(
            f"{resultado['relatorio']}: "
            f"{resultado['status']} - "
            f"{resultado['registros']} registros"
        )

        total_registros += resultado["registros"]

        if resultado["status"] != "Concluído":
            erros += 1

    print("-" * 55)
    print(f"Total de registros importados: {total_registros}")
    print(f"Relatórios com erro: {erros}")

    if erros == 0:
        print("\nTODOS OS RELATÓRIOS FORAM IMPORTADOS!")
    else:
        print("\nATENÇÃO: EXISTEM RELATÓRIOS COM ERRO.")

    print("=" * 55)


if __name__ == "__main__":
    main()
