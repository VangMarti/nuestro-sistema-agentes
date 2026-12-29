# Estado del Sistema de Agentes — 29 Dic 2026

## Objetivo
Sistema multi-agente propio, construido desde cero en Python, sin frameworks pesados (LangChain, etc.).  
Diseñado para aprender y para poder automatizar tareas en segundo plano.

## Estructura actual

```
nuestro_sistema/
├── agents/
│   ├── base_agent.py     # Cerebro base (ciclo ReAct: Thought → Action → Observation)
│   └── team.py           # Orquestador + equipo completo
├── tools/
│   ├── code_executor.py  # Ejecuta código Python de forma aislada
│   └── web_search.py     # Búsqueda web simple (DuckDuckGo, sin API key)
├── memory/
│   └── simple_memory.py  # Memoria persistente en JSON
├── llm_client.py         # Cliente LLM con reintentos (soporta Groq, OpenAI, xAI...)
├── main.py               # Punto de entrada
├── autonomo.py           # Modo autónomo / segundo plano
└── ESTADO_SISTEMA.md     # Este archivo
```

## Equipo de agentes

| Agente          | Rol                                      | Herramientas              |
|-----------------|------------------------------------------|---------------------------|
| **Orquestador** | Planifica la tarea y decide el orden     | —                         |
| **Investigador**| Busca información actual en internet     | `search_web`              |
| **Coder**       | Escribe y **ejecuta** código Python      | `execute_python_code`     |
| **Documentador**| Explica y documenta de forma clara       | —                         |
| **Revisor**     | Control de calidad final                 | —                         |

## Mejoras aplicadas

- Reintentos automáticos con espera creciente cuando hay error 429 (rate limit de Groq)
- El Coder está instruido para **siempre ejecutar** el código que escribe
- Memoria desactivada por defecto en el Coder (evita contaminación)
- Pequeña pausa entre agentes para respetar límites de la API gratuita
- Los resultados de todos los agentes se acumulan y se pasan al siguiente
- Memoria persistente compartida
- El Revisor da veredicto final (APROBADO o mejoras)
- **Modo autónomo** listo

## Cómo ejecutarlo

```bash
export GROQ_API_KEY="tu-clave"
python3 main.py

# Modo autónomo
python3 autonomo.py --loop
```

## Notas técnicas

- Modelo actual por defecto: `openai/gpt-oss-20b` en Groq (free tier)
- Todo el código es propio y legible
- No depende de LangChain ni CrewAI
- Pensado para poder seguir evolucionando fácilmente
