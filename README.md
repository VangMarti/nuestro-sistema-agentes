# Nuestro Sistema de Agentes

Sistema multi-agente de IA construido **desde cero** en Python puro (sin LangChain ni frameworks pesados).

## Equipo

| Agente | Rol |
|--------|-----|
| **Orquestador** | Planifica y decide qué agente actúa |
| **Investigador** | Busca información en internet |
| **Coder** | Escribe y ejecuta código Python |
| **Documentador** | Explica y documenta de forma clara |
| **Revisor** | Control de calidad final |

## Características

- Ciclo ReAct (Thought → Action → Observation)
- Memoria persistente
- Herramientas: ejecución de código + búsqueda web
- **Modo autónomo** (puede trabajar en segundo plano)
- Reintentos automáticos ante rate limits
- Ejecución de código aislada (Docker preferido)
- Tests unitarios

## Cómo usarlo

Instala las dependencias (`pip install -r requirements.txt`) y, si puedes, Docker (`docker pull python:3.12-slim`).

Sin Docker (solo desarrollo de confianza):
```bash
export PERMITIR_EJECUCION_SIN_AISLAR=1
```

Pruebas: `python3 -m unittest discover tests`

1. Pon tu API key de Groq como variable de entorno:
   ```bash
   export GROQ_API_KEY="tu-clave-aqui"
   ```

2. Ejecuta una tarea manual:
   ```bash
   python3 main.py
   ```

3. Modo autónomo (deja tareas en `tareas/pendientes.json`):
   ```bash
   python3 autonomo.py --loop
   ```

## Estructura

Ver `ESTADO_SISTEMA.md` para el detalle completo del estado del proyecto.

Construido paso a paso como ejercicio de aprendizaje.
