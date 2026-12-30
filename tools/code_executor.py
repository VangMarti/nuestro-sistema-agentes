"""
Herramienta: Ejecutar código Python.
Esta es una de las "manos" del agente.

Preferencia de seguridad:
1. Si hay Docker → ejecuta en contenedor aislado (sin red, read-only, límites).
2. Si no hay Docker y PERMITIR_EJECUCION_SIN_AISLAR=1 → ejecuta local con -I.
3. Si no hay Docker y no hay permiso → no ejecuta.
"""

import os
import shutil
import subprocess
import sys
import tempfile
import uuid
from typing import Dict, Any

IMAGE = "python:3.12-slim"


def _result(success, output="", error="", returncode=-1):
    return {
        "success": success,
        "output": (output or "")[:4000],
        "error": (error or "")[:2000],
        "returncode": returncode,
    }


def execute_python_code(code: str, timeout: int = 10) -> Dict[str, Any]:
    name = f"agente-{uuid.uuid4().hex[:12]}"
    docker = shutil.which("docker")

    if docker:
        cmd = [
            docker, "run", "--rm", "-i",
            "--name", name,
            "--network", "none",
            "--read-only",
            "--user", "65534:65534",
            "--cap-drop", "ALL",
            "--security-opt", "no-new-privileges",
            "--memory", "256m",
            "--cpus", "1",
            "--pids-limit", "64",
            IMAGE, "python", "-I", "-",
        ]
        env = None
    elif os.getenv("PERMITIR_EJECUCION_SIN_AISLAR") == "1":
        cmd = [sys.executable, "-I", "-"]
        env = {"PATH": os.defpath}
        if "SYSTEMROOT" in os.environ:
            env["SYSTEMROOT"] = os.environ["SYSTEMROOT"]
    else:
        return _result(
            False,
            error=(
                "Docker no está disponible: no se ejecuta código sin aislamiento. "
                "Opciones: instala Docker, o exporta PERMITIR_EJECUCION_SIN_AISLAR=1 "
                "(solo en entornos de confianza)."
            ),
        )

    try:
        with tempfile.TemporaryDirectory() as cwd:
            r = subprocess.run(
                cmd, input=code, capture_output=True, text=True,
                timeout=timeout, env=env, cwd=cwd,
            )
        return _result(r.returncode == 0, r.stdout.strip(), r.stderr.strip(), r.returncode)
    except subprocess.TimeoutExpired:
        if docker:
            subprocess.run([docker, "kill", name], capture_output=True)
        return _result(False, error=f"El código tardó más de {timeout} segundos y se canceló.")
    except Exception as e:
        return _result(False, error=str(e))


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
            "description": "El código Python completo a ejecutar",
        }
    },
}
