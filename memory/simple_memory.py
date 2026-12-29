"""
Memoria simple y persistente del agente.
Guarda lo que el agente ha hecho en un archivo JSON.
Así puede recordar entre ejecuciones (importante para trabajar solo).
"""

import json
import os
from datetime import datetime
from typing import List, Dict, Any


class SimpleMemory:
    def __init__(self, filepath: str = "memory/agent_memory.json"):
        self.filepath = filepath
        os.makedirs(os.path.dirname(filepath), exist_ok=True)
        self.memories: List[Dict[str, Any]] = self._load()

    def _load(self) -> List[Dict[str, Any]]:
        if os.path.exists(self.filepath):
            try:
                with open(self.filepath, "r", encoding="utf-8") as f:
                    return json.load(f)
            except Exception:
                return []
        return []

    def _save(self):
        with open(self.filepath, "w", encoding="utf-8") as f:
            json.dump(self.memories, f, ensure_ascii=False, indent=2)

    def add(self, task: str, result: str, notes: str = ""):
        entry = {
            "timestamp": datetime.now().isoformat(timespec="seconds"),
            "task": task,
            "result": result,
            "notes": notes
        }
        self.memories.append(entry)
        self.memories = self.memories[-50:]
        self._save()

    def get_recent(self, n: int = 5) -> str:
        if not self.memories:
            return "No hay memorias anteriores."
        
        recent = self.memories[-n:]
        text = ""
        for m in recent:
            text += f"- [{m['timestamp']}] Tarea: {m['task']}\n  Resultado: {m['result'][:200]}...\n"
        return text

    def clear(self):
        self.memories = []
        self._save()
