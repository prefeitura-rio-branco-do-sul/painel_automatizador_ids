import http.client
import re
import socket
import time
import urllib.parse
from core.src.core.logger import log
from src.core.config import Config
from core.src.services.cast_service import CastService

class ScraperService:
    @staticmethod
    def relay_mdns_for_chrome(duration_sec: float = 2.5):
        """
        Delega para o serviço compartilhado CastService.
        """
        return CastService.relay_mdns_for_chrome(duration_sec=duration_sec)

    @staticmethod
    def fetch_cast_devices(force_scan: bool = False, timeout: float = 0.6) -> list[str]:
        """
        Delega para o serviço compartilhado CastService.
        """
        return CastService.fetch_cast_devices(force_scan=force_scan, timeout=timeout)

    @staticmethod
    def _fetch_units_fast_http(url: str) -> list[str]:
        """
        Extrai a lista de unidades diretamente da API Ajax do UniGUI (idspaiele.dll/HandleEvent)
        reutilizando uma única conexão HTTPS Keep-Alive, sem precisar abrir o navegador (~0.3s).
        """
        t0 = time.time()
        clean_url = url.rstrip("/")
        parsed = urllib.parse.urlsplit(clean_url)
        conn_cls = http.client.HTTPSConnection if parsed.scheme == "https" else http.client.HTTPConnection
        conn = conn_cls(parsed.netloc, timeout=8)

        try:
            base_path = parsed.path or "/"
            conn.request("GET", base_path, headers={"Connection": "keep-alive"})
            resp1 = conn.getresponse()
            html = resp1.read().decode("utf-8", errors="ignore")

            m_sid = re.search(r'_S_ID:\s*"([^"]+)"|FRM_([A-Za-z0-9_]+)', html)
            sid = (m_sid.group(1) or m_sid.group(2)) if m_sid else ""
            if not sid:
                return []

            m_obj = re.search(r"HandleEvent\?IsEvent=1&Obj=([A-Za-z0-9_]+)&Evt=data", html)
            obj_id = m_obj.group(1) if m_obj else "O43"

            query_path = f"{base_path}/HandleEvent?IsEvent=1&Obj={obj_id}&Evt=data&_S_ID={sid}&query=&page=1&start=0&limit=50"
            conn.request(
                "GET",
                query_path,
                headers={
                    "UniSessionId": sid,
                    "_S_ID": sid,
                    "X-Requested-With": "XMLHttpRequest",
                    "Connection": "close",
                },
            )
            resp2 = conn.getresponse()
            raw_data = resp2.read().decode("utf-8", errors="ignore")

            unidades = [m.group(1).strip() for m in re.finditer(r'"val"\s*:\s*"([^"]+)"', raw_data) if m.group(1).strip()]
            if unidades:
                log.info(f"Foram capturadas {len(unidades)} unidades via HTTP direto em {time.time() - t0:.2f}s.")
            return unidades
        finally:
            try:
                conn.close()
            except Exception:
                pass

    @staticmethod
    def fetch_units() -> list[str]:
        """
        Obtém as unidades disponíveis no painel. Tenta primeiro via requisição HTTP Keep-Alive direta
        ao endpoint do UniGUI (~0.3s) e utiliza o Playwright em modo headless apenas como fallback.
        
        Returns:
            list[str]: Lista de unidades capturadas ou vazia se houver erro.
        """
        url = Config.get_app_config().get("url")
        if not url:
            log.error("URL do painel não configurada.")
            return []

        # 1. Rota ultra-rápida via HTTP Keep-Alive direto na store ExtJS/UniGUI (sem abrir navegador)
        try:
            unidades = ScraperService._fetch_units_fast_http(url)
            if unidades:
                return unidades
        except Exception as fast_err:
            log.warning(f"Busca rápida HTTP falhou ({fast_err}), recorrendo ao fallback via Playwright...")

        # 2. Fallback via Playwright Headless caso a estrutura da página mude
        ScraperService._ensure_event_loop()
            
        unidades = []
        try:
            from playwright.sync_api import sync_playwright
            with sync_playwright() as p:
                browser_kwargs = {
                    "headless": True,
                    "args": [
                        "--disable-infobars",
                        "--disable-gpu",
                        "--disable-extensions"
                    ]
                }
                
                browser_executable_path = Config.get_browser_executable_path()
                if browser_executable_path:
                    browser_kwargs["executable_path"] = browser_executable_path
                    
                browser = p.chromium.launch(**browser_kwargs)
                context = browser.new_context()
                page = context.new_page()
                
                log.info(f"Acessando URL {url} para capturar unidades (fallback Playwright)...")
                page.goto(url, wait_until="domcontentloaded", timeout=30000)
                
                trigger_selector = "div#O3F_id-trigger-t1"
                page.wait_for_selector(trigger_selector, timeout=15000)
                page.click(trigger_selector)
                
                list_selector = "ul#O3F_id-picker-listEl li"
                page.wait_for_selector(list_selector, timeout=10000)
                
                li_elements = page.locator(list_selector).all()
                for li in li_elements:
                    text = li.inner_text().strip()
                    if text:
                        unidades.append(text)
                        
                browser.close()
                log.info(f"Foram capturadas {len(unidades)} unidades via fallback.")
        except Exception as e:
            log.error(f"Erro ao capturar unidades via web scraping: {e}")
            
        return unidades
