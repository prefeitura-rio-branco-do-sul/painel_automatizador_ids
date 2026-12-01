from dotenv import load_dotenv
from core.src.core.base_config import BaseConfig

# Carrega as variáveis do .env se o arquivo existir na raiz
load_dotenv()


class Config(BaseConfig):
    TITULO_APP = "Painel de Chamamento - Inicializador Autônomo"
    APP_VERSION = "1.9.2"
    REGISTRY_PATH = r"SOFTWARE\PMRBS\InicializadorPainelIDS"
    APP_DATA_FOLDER_NAME = "PMRBS Inicializador do Painel IDS"

    DEFAULT_PANEL_URL = "https://riobrancodosul-saude.ids.inf.br/riobrancodosul/painel/idspaiele.dll"
    DEFAULT_EXTENSION_ID = "gclbcjhjbpibjakacaakcgdomkkefmaj"
    DEFAULT_EXTENSION_URL = "https://raw.githubusercontent.com/prefeitura-rio-branco-do-sul/extensao_painel_ids/main/updates.xml"
    DEFAULT_GITHUB_REPO = "prefeitura-rio-branco-do-sul/painel_automatizador_ids"
    EXTENSION_FORCELIST_SLOT = "1"

    ADMIN_URL_LABEL = "URL Base do Painel (idspaiele.dll)"
    LOGO_URL = "https://riobrancodosul-saude.ids.inf.br/riobrancodosul/painel/idspaiele.dll/cache/idspaiele_dll/res/__9DC5026FCACE651F689369A7.png"
    BACKGROUND_IMAGE_URL = "https://riobrancodosul-saude.ids.inf.br/riobrancodosul/painel/idspaiele.dll/cache/idspaiele_dll/res/__3587E3128E764997C49FFA58.jpg"
    UPDATER_USER_AGENT = "PMRBS-InicializadorPainelIDS-Updater"
