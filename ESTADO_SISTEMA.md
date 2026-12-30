# Estado del Sistema de Agentes — v2 (30 Dic 2026)

## Objetivo
Sistema multi-agente propio, construido desde cero en Python, sin frameworks pesados (LangChain, etc.).  
Diseñado para aprender y para poder automatizar tareas en segundo plano.

## Estructura actual

```
nuestro_sistema/
├── agents/
│   ├── base_agent.py     # Cerebro base (ReAct) + AgentError + anti-alucinación
│   └── team.py           # Orquestador + equipo + parse_veredicto JSON
├── tools/
│   ├── code_executor.py  # Ejecución aislada (Docker preferido)
│   └── web_search.py     # Búsqueda DuckDuckGo sin API key
├── memory/
│   └── simple_memory.py  # Memoria persistente JSON
├── tests/
│   └── test_sistema.py   # 9 tests unitarios
├── llm_client.py         # LLMError + reintentos inteligentes
├── main.py
├── autonomo.py           # Modo segundo plano (cola robusta)
├── requirements.txt
└── ESTADO_SISTEMA.md
```

## Equipo

| Agente | Rol | Herramientas |
|--------|-----|--------------|
| Orquestador | Planifica | — |
| Investigador | Busca en internet | search_web |
| Coder | Escribe y ejecuta código | execute_python_code |
| Documentador | Explica en claro | — |
| Revisor | Calidad final (JSON estricto) | — |

## Mejoras v2 (perfilado)

- code_executor con Docker (sin red, read-only, límites) o fallback controlado
- LLMError; no reintentar 401/400; respetar Retry-After
- AgentError al agotar pasos
- El agente no acepta Final Answer inventado tras un Action en la misma respuesta
- Revisor solo aprueba con `{"aprobado": true}`
- autonomo no borra tareas añadidas mientras corre
- 9 tests unitarios (seguridad, cola, veredicto, anti-alucinación)

## Cómo ejecutarlo

```bash
export GROQ_API_KEY="tu-clave"
# Sin Docker (solo entornos de confianza):
export PERMITIR_EJECUCION_SIN_AISLAR=1

pip install -r requirements.txt
python3 -m unittest discover tests
python3 main.py
python3 autonomo.py --loop
```

## Notas

- Modelo por defecto: `openai/gpt-oss-20b` (Groq free tier)
- Sin LangChain ni CrewAI
- Código legible y propio
