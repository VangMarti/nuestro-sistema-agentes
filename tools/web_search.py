"""
Herramienta de búsqueda web simple (sin API key).
Usa DuckDuckGo HTML para obtener resultados básicos.
"""

import requests
from typing import Dict, Any, List
import re
from html import unescape


def search_web(query: str, max_results: int = 4) -> Dict[str, Any]:
    try:
        url = "https://html.duckduckgo.com/html/"
        headers = {
            "User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36"
        }
        data = {"q": query}
        
        response = requests.post(url, data=data, headers=headers, timeout=12)
        response.raise_for_status()
        html = response.text

        results = []
        pattern = r'<a rel="nofollow" class="result__a" href="(.*?)">(.*?)</a>'
        matches = re.findall(pattern, html, re.DOTALL)

        for href, title in matches[:max_results]:
            title_clean = re.sub(r"<.*?>", "", title).strip()
            title_clean = unescape(title_clean)
            if title_clean and href.startswith("http"):
                results.append({
                    "title": title_clean,
                    "url": href
                })

        if not results:
            return {
                "success": False,
                "query": query,
                "results": [],
                "message": "No se encontraron resultados claros."
            }

        return {
            "success": True,
            "query": query,
            "results": results
        }

    except Exception as e:
        return {
            "success": False,
            "query": query,
            "results": [],
            "error": str(e)
        }


TOOL_DESCRIPTION = {
    "name": "search_web",
    "description": (
        "Busca información actual en internet. "
        "Úsala cuando necesites datos, noticias, definiciones o referencias externas. "
        "Devuelve títulos y enlaces de los resultados principales."
    ),
    "parameters": {
        "query": {
            "type": "string",
            "description": "La consulta de búsqueda (en español o inglés)"
        }
    }
}
