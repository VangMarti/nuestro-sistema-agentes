"""
Modo autónomo del equipo de agentes.
Puede trabajar solo mientras no estás.

Uso:
  python3 autonomo.py              → procesa las tareas pendientes una vez
  python3 autonomo.py --loop       → se queda corriendo y revisa periódicamente
"""

import json
import os
import time
import argparse
from datetime import datetime
from pathlib import Path

from agents.team import Team
from llm_client import create_groq_client
from memory.simple_memory import SimpleMemory


BASE_DIR = Path(__file__).parent
TAREAS_FILE = BASE_DIR / "tareas" / "pendientes.json"
RESULTADOS_DIR = BASE_DIR / "tareas" / "resultados"
MEMORY_FILE = BASE_DIR / "memory" / "agent_memory.json"


def cargar_tareas():
    if not TAREAS_FILE.exists():
        return []
    try:
        with open(TAREAS_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
            return data if isinstance(data, list) else []
    except Exception:
        return []


def guardar_tareas(tareas):
    TAREAS_FILE.parent.mkdir(parents=True, exist_ok=True)
    with open(TAREAS_FILE, "w", encoding="utf-8") as f:
        json.dump(tareas, f, ensure_ascii=False, indent=2)


def guardar_resultado(tarea_id: str, tarea: str, resultado: str):
    RESULTADOS_DIR.mkdir(parents=True, exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = RESULTADOS_DIR / f"{timestamp}_{tarea_id}.txt"
    
    with open(filename, "w", encoding="utf-8") as f:
        f.write(f"ID: {tarea_id}\n")
        f.write(f"Fecha: {datetime.now().isoformat(timespec='seconds')}\n")
        f.write(f"Tarea:\n{tarea}\n\n")
        f.write("=" * 50 + "\n")
        f.write("RESULTADO DEL EQUIPO:\n")
        f.write("=" * 50 + "\n")
        f.write(resultado)
    
    print(f"   💾 Resultado guardado en: {filename.name}")
    return filename


def procesar_tareas(team: Team, solo_una: bool = False):
    tareas = cargar_tareas()
    
    if not tareas:
        print("📭 No hay tareas pendientes.")
        return 0
    
    print(f"📋 Tareas pendientes: {len(tareas)}")
    procesadas = 0
    restantes = []
    completadas = []
    
    for i, item in enumerate(tareas):
        if isinstance(item, str):
            tarea_id = f"tarea_{i+1}"
            texto = item
        else:
            tarea_id = item.get("id", f"tarea_{i+1}")
            texto = item.get("tarea", str(item))
        
        print("\n" + "🟢" * 30)
        print(f"Procesando: [{tarea_id}]")
        print(f"Tarea: {texto[:120]}{'...' if len(texto) > 120 else ''}")
        print("🟢" * 30)
        
        try:
            resultado = team.run(texto)
            guardar_resultado(tarea_id, texto, resultado)
            procesadas += 1
            completadas.append(item)
            actuales = cargar_tareas()
            if item in actuales:
                actuales.remove(item)
                guardar_tareas(actuales)
            print(f"✅ Tarea [{tarea_id}] completada.")
        except Exception as e:
            print(f"❌ Error en tarea [{tarea_id}]: {e}")
            restantes.append(item)
            continue
        
        if solo_una:
            break
        
        time.sleep(3)
    
    pendientes = len(cargar_tareas())
    print(f"\n📊 Resumen: {procesadas} tarea(s) completada(s). Quedan {pendientes} pendiente(s).")
    return procesadas


def main():
    parser = argparse.ArgumentParser(description="Modo autónomo del equipo de agentes")
    parser.add_argument("--loop", action="store_true", help="Se queda corriendo y revisa periódicamente")
    parser.add_argument("--intervalo", type=int, default=60, help="Segundos entre revisiones en modo loop (default 60)")
    parser.add_argument("--una", action="store_true", help="Procesa solo la primera tarea y termina")
    args = parser.parse_args()

    print("=" * 60)
    print("🤖 MODO AUTÓNOMO DEL EQUIPO DE AGENTES")
    print("=" * 60)
    print(f"Archivo de tareas: {TAREAS_FILE}")
    print(f"Resultados en:     {RESULTADOS_DIR}")
    print()

    client = create_groq_client()  # Lee la clave de la variable de entorno GROQ_API_KEY
    memory = SimpleMemory(filepath=str(MEMORY_FILE))
    team = Team(llm_call=client.chat, memory=memory)

    if args.loop:
        print(f"🔄 Modo bucle activado. Revisando cada {args.intervalo} segundos.")
        print("   (Pulsa Ctrl+C para detener)\n")
        try:
            while True:
                procesar_tareas(team, solo_una=False)
                print(f"\n😴 Esperando {args.intervalo}s hasta la próxima revisión...")
                time.sleep(args.intervalo)
        except KeyboardInterrupt:
            print("\n\n🛑 Modo autónomo detenido por el usuario.")
    else:
        procesar_tareas(team, solo_una=args.una)
        print("\n✅ Ejecución terminada.")


if __name__ == "__main__":
    main()
