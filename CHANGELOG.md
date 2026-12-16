# Registro de Alterações (Changelog)

Todas as modificações notáveis neste projeto são documentadas neste arquivo.

## [1.9.5] - 2026-12-16

### Corrigido
- Sincronizado submódulo `painel_automatizador_core` para a versão `1.2.1` com higienização completa da sessão do perfil persistente do Chrome:
  - **Fim do acúmulo de abas antigas**: limpa os arquivos de sessão persistida (`Default/Sessions/` e `Current/Last Session/Tabs`) antes e após cada execução e força `session.restore_on_startup = 5`, mantendo extensões, cookies e cache intactos.
  - **Eliminação de abas `about:blank` extras**: fecha automaticamente páginas excedentes criadas na abertura do contexto persistente (`BrowserSessionRunner._close_extra_pages()`).
  - **Supressão de popups nativos do Chrome**: marca encerramento limpo (`exit_type = "Normal"`, `exited_cleanly = True`) e desativa tradução automática e gerenciador de senhas (`translate.enabled = False`, `password_manager_enabled = False`, além de `--disable-features=Translate,OptimizationHints`, `--disable-session-crashed-bubble`, `--hide-crash-restore-bubble`, `--no-first-run` e `--no-default-browser-check`), evitando os avisos *"Deseja restaurar abas?"*, *"Deseja traduzir a página?"* e *"Salvar senha?"*.

---

## [1.9.4] - 2026-12-02

### Corrigido
- Corrigida corrupção do arquivo `core/bin/vdd/MttVDD.inf` (UTF-16LE) causada pela regra `*.inf text eol=crlf` no `.gitattributes` do core, que impedia a instalação do driver de monitor virtual (`pnputil` / `devcon`).
- Atualizado `installer/build.py` para utilizar o staging local ASCII compartilhado (`core/installer/build_base.py`), evitando o erro `LNK1104` do MSVC ao compilar em caminhos com caracteres Unicode ou unidades de rede SMB.
- Habilitado `SetupLogging=yes` no instalador Inno Setup para gravação automática de logs de instalação em `%TEMP%`.

---

## [1.9.3] - 2026-12-02

### Modificado
- Atualizado submódulo `painel_automatizador_core` para a versão `1.2.0` (arquitetura CSS em 2 camadas `base.css` + `theme.css`, `BaseConfig`, `BrowserSessionRunner` e política multi-slot `ExtensionInstallForcelist`).
- Migrado o tema visual do IDS Saúde para `src/ui/static/css/theme.css` e removida a cópia duplicada `src/ui/static/css/base.css` (eliminando conflito de inclusão no Nuitka).
- Eliminadas ~700 linhas de código duplicado em `config.py`, `automation.py` e `view.py` migrando integralmente para os serviços compartilhados do core.

### Corrigido
- Corrigida definitivamente a exibição intermitente do banner `"Você está usando sinal. linha comando não sup.: --no-sandbox"` no Chrome ativando `chromium_sandbox=True` e ignorando `--no-sandbox` e `--enable-automation` no Playwright.
- Corrigidos imports internos de logger em `src/ui/view.py` e chamada legada em `src/services/scraper.py`.
- Redirecionamento automático de `chrome_profile` e `webview2` para disco local NTFS quando executado em modo dev a partir de unidade de rede SMB.

---

## [1.9.2] - 2026-11-30

### Modificado
- Desacoplamento da arquitetura central para o submódulo `painel_automatizador_core` (`https://github.com/prefeitura-rio-branco-do-sul/painel_automatizador_core`).
- Compartilhamento de drivers de vídeo virtual (`VirtualDisplayManager` / VDD), repositório DPAPI (`CredentialsRepository`), logger e templates administrativos.
- Atualização das URLs da extensão corporativa para o repositório renomeado `extensao_painel_ids`.
- Atualização do repositório padrão de auto-atualização para `prefeitura-rio-branco-do-sul/painel_automatizador_ids`.
- Inclusão e compilação do submódulo `core` no Nuitka e Inno Setup 6.

---

## [1.9.1] - 2026-11-26

### Corrigido
- Removida a flag não suportada `--no-sandbox` do Chromium em `automation.py` e `scraper.py`, eliminando a barra de aviso persistente ao iniciar o navegador.
- Corrigido erro de inicialização do Microsoft Edge WebView2 (`EBWebView`) ao abrir a interface de administração (`--config`) a partir de usuários não-administradores via elevação UAC.
- Isolados os diretórios de dados do WebView2 (`webview2_user` no perfil local e `webview2_admin` em ProgramData) e configurado `WEBVIEW2_USER_DATA_FOLDER` explicitamente.
- Sanitização das variáveis de ambiente (`TEMP` e `TMP`) no modo administrativo para prevenir bloqueios de ACL em perfis de outros usuários.
- Atualizado o script do Inno Setup (`setup_base.iss`) com permissões explícitas (`users-modify`) para as novas pastas de cache e arquivos temporários.

---

## [1.9.0] - 2026-11-25

### Adicionado
- Serviço nativo de Auto-Atualização (`UpdaterService`) integrado ao GitHub Releases e Inno Setup, com download assíncrono e aplicação silenciosa (`/VERYSILENT`).
- Verificação e aplicação automática de updates antes da inicialização do painel no modo autônomo (`--auto`).
- Painel Administrativo (`--config`) com verificação manual de atualizações e botão de instalação com um clique.
- Script automatizado de criação de releases (`scripts/release.py`) com sincronização de versão, compilação Nuitka/Inno Setup e publicação via GitHub CLI.

---

## [1.8.0] - 2026-11-18

### Adicionado
- Suporte a extensões de customização de estilo do Google Chrome e Microsoft Edge via políticas corporativas (`ExtensionInstallForcelist`).
- Configuração de perfil persistente compartilhado (`launch_persistent_context`) em `C:\ProgramData\PMRBS Inicializador do Painel IDS\chrome_profile`, eliminando o download assíncrono repetitivo da extensão e mantendo dados e cache salvos em disco.
- Gerenciamento de extensões integrado ao assistente do Instalador Inno Setup (`setup_base.iss`) com parâmetros pré-configurados para a URL de atualização (`updates.xml`) e ID da extensão.
- Painel Administrativo da TI (`--config`) atualizado para exibir e salvar as URLs e IDs de extensões diretamente no Registro do Windows com elevação de Administrador.
- Suporte a variáveis de ambiente `.env` para testes em ambiente de desenvolvimento (`PAINEL_EXTENSION_URL` e `PAINEL_EXTENSION_ID`).
- Tratamento resiliente de permissões para arquivos de log rotativos em ambientes restritos.

---

## [1.7.0] - 2026-11-05

### Adicionado
- Transmissão automática de tela para TVs via Google Cast utilizando o domínio `Cast` do Chrome DevTools Protocol (CDP `Cast.startDesktopMirroring`).
- Descoberta instantânea de dispositivos Google Cast na rede local via pacotes UDP mDNS (`_googlecast._tcp.local` na porta 5353) em ~100ms, sem necessidade de abrir o navegador.
- Busca ultra-rápida de unidades de atuação via requisição direta HTTP Keep-Alive ao endpoint do UniGUI (`idspaiele.dll/HandleEvent`) em ~150ms.
- Fallback automático com Playwright em modo headless caso a estrutura da requisição HTTP mude.
- Armazenamento global de credenciais criptografadas por computador em `C:\ProgramData` via DPAPI com a flag `CRYPTPROTECT_LOCAL_MACHINE`, viabilizando auto-inicialização multiusuário e via GPO.
- Interface gráfica adaptável baseada na área útil do monitor (`SPI_GETWORKAREA`) e layout responsivo.

---

## [1.6.0] - 2026-11-04

### Adicionado
- Extração dinâmica de unidades disponíveis via web scraping no momento do login.
- Configuração automatizada do monitor virtual auxiliar (VDD) via DevCon e driver `MttVDD`, com verificação PowerShell no instalador para impedir duplicação de dispositivos.
- Sistema de logs rotativos na pasta `logs/` com retenção automática dos 10 registros mais recentes.

---

## [1.5.0] - 2026-11-03

### Modificado
- Migração completa do processo de compilação do PyInstaller para código nativo C via **Nuitka** standalone.
- Reestruturação da arquitetura interna do projeto em módulos dedicados (`core`, `drivers`, `services`, `ui`).
- Suporte ao runtime Microsoft Edge WebView2 nativo no Windows 10 e 11.

---

## [1.4.0] - 2026-10-30

### Adicionado
- Suporte nativo à arquitetura 64-bit no instalador Inno Setup.
- Integração da interface de login com o WebView2.
- Correção no posicionamento e dimensionamento da janela do navegador no monitor virtual.

---

## [1.0.0] - 2026-10-25

### Adicionado
- Versão inicial funcional do automatizador de login e exibição do painel eletrônico IDS Saúde.
- Automação de navegação e autenticação com Playwright no navegador Chromium.
- Isolamento da exibição do painel em monitor virtual dedicado.
