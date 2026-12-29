"""
BaseAgent - El cerebro básico de nuestro sistema de agentes.
Implementa el ciclo Thought → Action → Observation (ReAct).
"""

from typing import List, Dict, Any, Optional, Callable
import json
import re


class BaseAgent:
    def __init__(
        self,
        name: str,
        system_prompt: str,
        tools: Dict[str, Callable],
        tool_descriptions: List[Dict],
        max_steps: int = 8,
        llm_call: Optional[Callable] = None,
        memory=None
    ):
        self.name = name
        self.system_prompt = system_prompt
        self.tools = tools
        self.tool_descriptions = tool_descriptions
        self.max_steps = max_steps
        self.llm_call = llm_call
        self.memory = memory
        self.use_memory = False       # Por defecto OFF para evitar contaminación
        self.history: List[Dict[str, str]] = []

    def _build_prompt(self, user_task: str) -> str:
        tools_lines = []
        for t in self.tool_descriptions:
            tools_lines.append(f"- {t['name']}: {t['description']}")
        tools_text = "\n".join(tools_lines)

        history_text = ""
        for i, step in enumerate(self.history, 1):
            history_text += f"\nPaso {i}:\n"
            history_text += f"  Thought: {step.get('thought', '')}\n"
            if step.get('action'):
                history_text += f"  Action: {step['action']}\n"
            if step.get('observation'):
                obs = step['observation']
                if len(obs) > 400:
                    obs = obs[:400] + "..."
                history_text += f"  Observation: {obs}\n"

        memory_text = ""
        if self.memory and getattr(self, "use_memory", False):
            memory_text = f"\n(Memoria reciente - solo contexto, NO copies datos viejos):\n{self.memory.get_recent(1)}\n"

        prompt = f"""Eres el agente {self.name}.
{self.system_prompt}

Herramientas disponibles:
{tools_text}

Formato OBLIGATORIO de respuesta:

Si necesitas usar una herramienta:
Thought: [tu razonamiento]
Action: [nombre exacto de la herramienta]
Action Input: {{"code": "el código aquí"}}

Si ya terminaste:
Thought: [razonamiento final]
Final Answer: [respuesta completa al usuario]

{memory_text}
Historial de esta tarea:
{history_text if history_text else "Ninguno todavía."}

Tarea actual: {user_task}

Responde solo con el formato indicado.
"""
        return prompt

    def _parse_response(self, response: str) -> Dict[str, Any]:
        result = {
            "thought": "",
            "action": None,
            "action_input": None,
            "final_answer": None
        }

        final_match = re.search(r"Final Answer:\s*(.*)", response, re.DOTALL | re.IGNORECASE)
        if final_match:
            result["final_answer"] = final_match.group(1).strip()
            thought_match = re.search(r"Thought:\s*(.*?)(?=\nFinal Answer:)", response, re.DOTALL | re.IGNORECASE)
            if thought_match:
                result["thought"] = thought_match.group(1).strip()
            return result

        thought_match = re.search(r"Thought:\s*(.*?)(?=\nAction:|\nFinal Answer:|$)", response, re.DOTALL | re.IGNORECASE)
        if thought_match:
            result["thought"] = thought_match.group(1).strip()

        action_match = re.search(r"Action:\s*([^\n]+)", response, re.IGNORECASE)
        if action_match:
            result["action"] = action_match.group(1).strip()

        input_match = re.search(r"Action Input:\s*(.*?)(?=\nThought:|\nAction:|\nFinal Answer:|$)", response, re.DOTALL | re.IGNORECASE)
        if input_match:
            raw = input_match.group(1).strip()
            raw = re.sub(r"^```json\s*|\s*```$", "", raw).strip()
            try:
                result["action_input"] = json.loads(raw)
            except json.JSONDecodeError:
                if "code" not in raw.lower() and result["action"] == "execute_python_code":
                    result["action_input"] = {"code": raw}
                else:
                    result["action_input"] = raw

        return result

    def run(self, task: str) -> str:
        self.history = []
        
        print(f"\n🤖 Agente [{self.name}] recibido tarea: {task}\n")
        print("=" * 60)
        
        for step in range(1, self.max_steps + 1):
            print(f"\n--- Paso {step} ---")
            
            prompt = self._build_prompt(task)
            
            if self.llm_call is None:
                response = self._demo_response(task, step)
            else:
                try:
                    response = self.llm_call(prompt)
                except Exception as e:
                    response = f"Error al llamar al modelo: {e}"
            
            if response.startswith("Error al llamar"):
                print(f"⚠️  {response}")
                self.history.append({
                    "thought": "Error de conexión con el modelo",
                    "action": "ninguna",
                    "observation": response
                })
                continue
            
            print(f"Respuesta del modelo:\n{response[:600]}{'...' if len(response) > 600 else ''}\n")
            
            parsed = self._parse_response(response)
            thought = parsed["thought"]
            print(f"💭 Thought: {thought[:200]}{'...' if len(thought) > 200 else ''}")
            
            if parsed["final_answer"]:
                final = parsed["final_answer"]
                print(f"\n✅ Final Answer:\n{final}")
                
                if self.memory:
                    self.memory.add(task=task, result=final)
                    print("💾 Guardado en memoria.")
                
                return final
            
            action = parsed["action"]
            action_input = parsed["action_input"]
            
            if action and action in self.tools:
                print(f"🛠️  Action: {action}")
                print(f"📥 Input: {action_input}")
                
                try:
                    if isinstance(action_input, dict):
                        observation = self.tools[action](**action_input)
                    else:
                        observation = self.tools[action](action_input)
                    
                    if isinstance(observation, dict):
                        observation_str = json.dumps(observation, ensure_ascii=False, indent=2)
                    else:
                        observation_str = str(observation)
                except Exception as e:
                    observation_str = f"Error al ejecutar la herramienta: {str(e)}"
                
                print(f"👁️  Observation:\n{observation_str[:500]}{'...' if len(observation_str) > 500 else ''}")
                
                self.history.append({
                    "thought": thought,
                    "action": f"{action} → {action_input}",
                    "observation": observation_str
                })
            else:
                observation_str = f"Herramienta '{action}' no encontrada o Action inválida."
                print(f"⚠️  {observation_str}")
                self.history.append({
                    "thought": thought,
                    "action": str(action),
                    "observation": observation_str
                })
        
        return "Se alcanzó el límite de pasos sin llegar a una respuesta final."

    def _demo_response(self, task: str, step: int) -> str:
        if step == 1:
            return '''Thought: Voy a ejecutar el código pedido.
Action: execute_python_code
Action Input: {"code": "print(15 * 7)\\nprint(\'Hola desde el agente\')"}'''
        else:
            return '''Thought: Ya tengo el resultado.
Final Answer: El cálculo es 105 y el saludo se imprimió correctamente.'''
