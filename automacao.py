
import time
import logging

from pathlib import Path
from datetime import datetime

from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC


# ==========================================
# CONFIGURAÇÕES
# ==========================================

PASTA_PROJETO = Path(__file__).resolve().parent
PASTA_LOGS = PASTA_PROJETO / "logs"
PASTA_DOWNLOADS = PASTA_PROJETO / "downloads"

INTERVALO_MINUTOS = 30
INTERVALO_SEGUNDOS = INTERVALO_MINUTOS * 60

ABAS_RELATORIOS = [
    "Solicitações",
    "Contestações",
    "Bloqueios de Leito"
]

PASTAS_RELATORIOS = {
    "Solicitações": PASTA_DOWNLOADS / "solicitacoes",
    "Contestações": PASTA_DOWNLOADS / "contestacoes",
    "Bloqueios de Leito": PASTA_DOWNLOADS / "bloqueios_leito"
}

PASTA_LOGS.mkdir(parents=True, exist_ok=True)

for pasta in PASTAS_RELATORIOS.values():
    pasta.mkdir(parents=True, exist_ok=True)

navegador = None


logging.basicConfig(
    filename=str(PASTA_LOGS / "automacao_core.log"),
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    encoding="utf-8"
)


# ==========================================
# ACESSAR O CORE
# ==========================================

def acessar_core():

    global navegador

    opcoes = Options()

    opcoes.add_experimental_option(
        "debuggerAddress",
        "127.0.0.1:9222"
    )

    navegador = webdriver.Chrome(options=opcoes)

    print("Página atual:", navegador.current_url)
    print("Título:", navegador.title)


# ==========================================
# CONFIGURAR DESTINO DO DOWNLOAD
# ==========================================

def configurar_download(pasta):

    pasta.mkdir(parents=True, exist_ok=True)

    navegador.execute_cdp_cmd(
        "Page.setDownloadBehavior",
        {
            "behavior": "allow",
            "downloadPath": str(pasta.resolve())
        }
    )

    print(f"Destino configurado: {pasta}")


# ==========================================
# ACESSAR MENU DE RELATÓRIOS
# ==========================================

def acessar_relatorios(espera):

    print("\nClicando no botão Acessar...")

    botao_acessar = espera.until(
        EC.element_to_be_clickable(
            (By.CSS_SELECTOR, '[data-testid="acessar-button"]')
        )
    )

    botao_acessar.click()

    time.sleep(2)

    print("Clicando no menu Relatórios...")

    botao_relatorios = espera.until(
        EC.element_to_be_clickable((
            By.CSS_SELECTOR,
            'button:has(svg[data-icon="file-lines"])'
        ))
    )

    botao_relatorios.click()

    time.sleep(2)

    print("Menu Relatórios acessado!")


# ==========================================
# AGUARDAR CONCLUSÃO DO DOWNLOAD
# ==========================================

def aguardar_download(pasta, arquivos_anteriores):

    def download_concluido(driver):

        arquivos = list(pasta.iterdir())

        downloads_temporarios = [
            arquivo for arquivo in arquivos
            if arquivo.name.endswith(".crdownload")
        ]

        novos_arquivos = [
            arquivo for arquivo in arquivos
            if arquivo.is_file()
            and arquivo.name not in arquivos_anteriores
            and not arquivo.name.endswith(".crdownload")
        ]

        if novos_arquivos and not downloads_temporarios:

            return novos_arquivos[0]

        return False

    return WebDriverWait(
        navegador,
        300,
        poll_frequency=2
    ).until(download_concluido)


# ==========================================
# GERAR E BAIXAR RELATÓRIO
# ==========================================

def baixar_relatorio(nome_aba, espera):

    print("\n" + "=" * 55)
    print(f"INICIANDO: {nome_aba}")
    print("=" * 55)

    try:

        # 1. Configurar destino do download

        pasta_destino = PASTAS_RELATORIOS[nome_aba]

        configurar_download(pasta_destino)

        # 2. Acessar a aba correspondente

        botao_aba = espera.until(
            EC.element_to_be_clickable((
                By.XPATH,
                f"//button[.//p[normalize-space()='{nome_aba}']]"
            ))
        )

        botao_aba.click()

        time.sleep(2)

        print(f"Aba {nome_aba} acessada!")

        # 3. Acessar Modelos

        modelos = espera.until(
            EC.element_to_be_clickable((
                By.XPATH,
                "//button[normalize-space()='Modelos']"
            ))
        )

        modelos.click()

        time.sleep(2)

        # 4. Abrir menu de ações

        botao_menu = espera.until(
            EC.element_to_be_clickable((
                By.XPATH,
                "//button[@aria-label='Menu de ações']"
            ))
        )

        botao_menu.click()

        # 5. Selecionar Gerar relatório

        menu = espera.until(
            EC.visibility_of_element_located((
                By.XPATH,
                "(//div[@role='menu' and @data-state='open'])[last()]"
            ))
        )

        botao_gerar = menu.find_element(
            By.XPATH,
            ".//div[@role='menuitem' and normalize-space()='Gerar relatório']"
        )

        botao_gerar.click()

        print("Solicitação de geração enviada!")

        # 6. Aguardar painel de geração

        painel = espera.until(
            EC.presence_of_element_located((
                By.XPATH,
                "//div[@role='dialog' and @aria-label='Gerar relatório']"
            ))
        )

        # 7. Rolar painel até o final

        area_scroll = painel.find_element(
            By.XPATH,
            ".//div[contains(@class, 'overflow-auto')]"
        )

        navegador.execute_script(
            "arguments[0].scrollTop = arguments[0].scrollHeight;",
            area_scroll
        )

        time.sleep(1)

        # 8. Clicar em Gerar relatório

        botao_emitir = painel.find_element(
            By.XPATH,
            ".//button[@type='submit' and normalize-space()='Gerar relatório']"
        )

        espera.until(
            EC.element_to_be_clickable(botao_emitir)
        )

        botao_emitir.click()

        print("Relatório solicitado. Aguardando processamento...")

        # 9. Aguardar tabela

        espera.until(
            EC.presence_of_element_located(
                (By.CSS_SELECTOR, "table")
            )
        )

        # 10. Validar status da extração

        def extracao_concluida(driver):

            primeira_linha = driver.find_element(
                By.CSS_SELECTOR,
                "table tbody tr:first-child"
            )

            badge = primeira_linha.find_element(
                By.CSS_SELECTOR,
                '[data-slot="badge"]'
            )

            status = badge.text.strip()

            print(f"{nome_aba} - Status: {status}")

            if status == "Sucesso":
                return primeira_linha

            if status in ["Falha", "Erro"]:
                raise Exception(
                    f"Extração terminou com erro: {status}"
                )

            return False

        primeira_linha = WebDriverWait(
            navegador,
            600,
            poll_frequency=5
        ).until(extracao_concluida)

        print("Extração concluída com sucesso!")

        # 11. Identificar arquivos existentes

        arquivos_anteriores = {
            arquivo.name
            for arquivo in pasta_destino.iterdir()
            if arquivo.is_file()
        }

        # 12. Abrir menu de ações da primeira linha

        menu_acoes = primeira_linha.find_element(
            By.CSS_SELECTOR,
            'button[aria-label="Menu de ações"]'
        )

        menu_acoes.click()

        print("Menu de ações aberto!")

        # 13. Clicar em Baixar arquivo

        botao_baixar = espera.until(
            EC.element_to_be_clickable((
                By.XPATH,
                "//div[@role='menuitem' and normalize-space()='Baixar arquivo']"
            ))
        )

        botao_baixar.click()

        print(f"Download iniciado: {nome_aba}")

        # 14. Aguardar conclusão do download

        arquivo_baixado = aguardar_download(
            pasta_destino,
            arquivos_anteriores
        )

        print(
            f"Download concluído: {arquivo_baixado.name}"
        )

        logging.info(
            f"Download concluído: {nome_aba} - {arquivo_baixado}"
        )

        return True

    except Exception as erro:

        print(f"\nERRO em {nome_aba}: {erro}")

        logging.exception(
            f"Erro ao baixar relatório: {nome_aba}"
        )

        return False


# ==========================================
# EXECUTAR UM CICLO COMPLETO
# ==========================================

def executar_ciclo(espera):

    print("\n" + "=" * 55)
    print("INICIANDO NOVO CICLO CORE")
    print(datetime.now().strftime("%d/%m/%Y %H:%M:%S"))
    print("=" * 55)

    logging.info("Início do ciclo.")

    resultados = {}

    for nome_aba in ABAS_RELATORIOS:

        resultados[nome_aba] = baixar_relatorio(
            nome_aba,
            espera
        )

    # Resumo do ciclo

    print("\n" + "=" * 55)
    print("RESUMO DO CICLO")
    print("=" * 55)

    for aba, sucesso in resultados.items():

        status = "SUCESSO" if sucesso else "FALHA"

        print(f"{aba}: {status}")

    logging.info(
        f"Resultado do ciclo: {resultados}"
    )

    logging.info("Ciclo concluído.")


# ==========================================
# EXECUÇÃO CONTÍNUA
# ==========================================

def main():

    print("AUTOMAÇÃO CORE INICIADA")

    acessar_core()

    espera = WebDriverWait(navegador, 30)

    print("\nAUTENTICAÇÃO CONCLUÍDA.")

    acessar_relatorios(espera)

    print("\nIniciando rotina automática.")

    while True:

        executar_ciclo(espera)

        print(
            f"\nPróxima execução em "
            f"{INTERVALO_MINUTOS} minutos."
        )

        time.sleep(INTERVALO_SEGUNDOS)


# ==========================================
# INICIALIZAÇÃO
# ==========================================

if __name__ == "__main__":

    try:

        main()

    except KeyboardInterrupt:

        print("\nAUTOMAÇÃO ENCERRADA PELO USUÁRIO.")

        logging.info(
            "Automação encerrada pelo usuário."
        )

    except Exception as erro:

        print(f"\nERRO NA AUTOMAÇÃO: {erro}")

        logging.exception(
            "Falha geral na automação."
        )

    finally:

        if navegador:

            navegador.quit()

            print("Navegador encerrado.")
