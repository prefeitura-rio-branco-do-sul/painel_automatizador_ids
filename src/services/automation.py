from src.core.config import Config
from core.src.core.logger import log
from core.src.services.browser_runner import BrowserSessionRunner


class AutomationService:
    @staticmethod
    def _run_ids_login(page, credentials: dict, _cdp_client):
        """
        Executa a trilha de autenticação específica do sistema IDS Saúde (UniGUI / ExtJS).
        """
        log.info("Navegando até a URL do sistema IDS Saúde...")
        page.goto(Config.get_app_config().get("url"), wait_until="domcontentloaded")
        page.bring_to_front()

        page.wait_for_selector('input[name="O51"]')
        page.fill('input[name="O51"]', credentials["usuario"])
        page.fill('input[name="O55"]', credentials["senha"])

        log.info(f"Selecionando a unidade de atuação: {credentials['unidade']}")
        page.locator("div#O3F_id-trigger-t1").click()

        opcao_seletor = f'li.x-boundlist-item:has-text("{credentials["unidade"]}")'
        page.wait_for_selector(opcao_seletor)
        page.click(opcao_seletor)

        log.info("Efetuando o login automático no IDS Saúde...")
        page.wait_for_selector("#O4D_id")
        page.click("#O4D_id")

        log.info("Sistema IDS Saúde logado com sucesso e isolado no monitor virtual.")

    @staticmethod
    def run_panel(credentials: dict):
        """
        Inicia a sessão Chromium isolada no monitor virtual com espelhamento Google Cast
        via BrowserSessionRunner do core compartilhado e executa o login no IDS Saúde.
        """
        BrowserSessionRunner.run(
            credentials=credentials,
            on_page_ready=AutomationService._run_ids_login,
            enable_autoplay=True,
        )
