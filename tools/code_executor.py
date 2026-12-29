"""
Herramienta: Ejecutar código Python.
Esta es una de las "manos" del agente.
"""

import subprocess
import tempfile
import os
from typing import Dict, Any


def execute_python_code(code: str, timeout: int = 10) -> Dict[str, Any]:
    """
    Ejecuta código Python de forma aislada y devuelve el resultado.
    """
    with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False) as f:
        f.write(code)
        temp_path = f.name

    try:
        result = subprocess.run(
            ['python3', temp_path],
            capture_output=True,
            text=True,
            timeout=timeout
        )
        
        return {
            "success": result.returncode == 0,
            "output": result.stdout.strip() if result.stdout else "",
            "error": result.stderr.strip() if result.stderr else "",
            "returncode": result.returncode
        }
    except subprocess.TimeoutExpired:
        return {
            "success": False,
            "output": "",
            "error": f"El código tardó más de {timeout} segundos y se canceló.",
            "returncode": -1
        }
    except Exception as e:
        return {
            "success": False,
            "output": "",
            "error": str(e),
            "returncode": -1
        }
    finally:
        if os.path.exists(temp_path):
            os.remove(temp_path)


TOOL_DESCRIPTION = {
    "name": "execute_python_code",
    "description": (
        "Ejecuta código Python y devuelve el resultado. "
        "Úsala cuando necesites calcular algo, procesar datos, "
        "generar texto programáticamente o probar lógica. "
        "El código debe ser autónomo (no depende de archivos externos)."
    ),
    "parameters": {
        "code": {
            "type": "string",
            "description": "El código Python completo a ejecutar"
        }
    }
}
