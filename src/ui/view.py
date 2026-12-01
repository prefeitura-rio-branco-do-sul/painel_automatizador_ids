import webview
from src.core.config import Config
from core.src.core.credentials_repo import CredentialsRepository, SecureCredentials
from core.src.ui.base_api import BaseWebviewAPI
from core.src.utils.template_engine import TemplateEngine
from src.services.scraper import ScraperService
from core.src.core.logger import log


class LoginInterfaceAPI(BaseWebviewAPI):
    def __init__(self):
        super().__init__()
        self.credentials = None

    def fetch_units(self) -> list[str]:
        """
        Invocado pelo JS para carregar dinamicamente as unidades do IDS Saúde.
        """
        try:
            log.info("Recebida requisição JS para fetch_units...")
            unidades = ScraperService.fetch_units()
            log.info(f"fetch_units retornando {len(unidades)} unidades ao JS.")
            return unidades
        except Exception as e:
            log.error(f"Erro ao processar fetch_units: {e}")
            return []

    def process_login(self):
        """
        Invocado pelo JS quando o botão é clicado.
        O Python lê os valores diretamente da memória do WebView2,
        evitando o tráfego da senha em texto claro nos logs de IPC.
        """
        try:
            user = webview.windows[0].evaluate_js("document.getElementById('username').value;")
            password = webview.windows[0].evaluate_js("document.getElementById('password').value;")
            unidade = webview.windows[0].evaluate_js("document.getElementById('unidade').value;")
            dispositivo_cast = webview.windows[0].evaluate_js("document.getElementById('dispositivoCast').value;")
            save_pattern = webview.windows[0].evaluate_js("document.getElementById('salvarPadrao').checked;")

            self._authenticate(user, password, unidade, dispositivo_cast or "", save_pattern)
        except Exception as e:
            log.error(f"Erro ao capturar dados do DOM: {e}")
            self.show_alert("Falha de segurança ao ler o formulário.")

    def _authenticate(self, user: str, password: str, unidade: str, dispositivo_cast: str, save_pattern: bool):
        if save_pattern:
            CredentialsRepository.save(user, password, unidade, dispositivo_cast)

        if user and password and unidade:
            credentials = SecureCredentials()
            credentials["usuario"] = user
            credentials["senha"] = password
            credentials["unidade"] = unidade
            credentials["dispositivo_cast"] = dispositivo_cast

            self.credentials = credentials
            self.close_window()


class DesktopWindowManager:
    @staticmethod
    def capture_credentials() -> dict:
        """
        Abre a janela de login para o usuário e captura as credenciais fornecidas.
        """
        api = LoginInterfaceAPI()

        html_content = TemplateEngine.render(
            "login.html",
            "base.css",
            "login.js",
            {},
        )

        user_data_dir = Config.get_webview_data_dir(admin=False)
        win_w, win_h = Config.get_adaptive_window_size(600, 640)
        webview.create_window(
            title=Config.TITULO_APP,
            html=html_content,
            js_api=api,
            width=win_w,
            height=win_h,
            resizable=True,
            min_size=(380, 420),
        )
        webview.start(private_mode=False, storage_path=user_data_dir)
        return api.credentials
