"""
Punto de entrada - Equipo completo de agentes.
"""

from pathlib import Path

from agents.team import Team
from llm_client import create_groq_client
from memory.simple_memory import SimpleMemory


def main():
    client = create_groq_client()  # Lee la clave de la variable de entorno GROQ_API_KEY
    llm_call = client.chat

    memory = SimpleMemory(filepath=str(Path(__file__).parent / "memory" / "agent_memory.json"))
    team = Team(llm_call=llm_call, memory=memory)

    tarea = (
        "Quiero un pequeño script en Python que calcule el IMC (índice de masa corporal) "
        "de una persona de 70 kg y 1.75 m. "
        "Además, explica brevemente qué significa el resultado."
    )

    print("Lanzando el equipo completo...")
    resultado = team.run(tarea)

    print("\n" + "=" * 60)
    print("RESULTADO FINAL DEL EQUIPO:")
    print(resultado)


if __name__ == "__main__":
    main()
