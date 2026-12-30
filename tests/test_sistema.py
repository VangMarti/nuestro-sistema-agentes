import json, os, tempfile, unittest
from pathlib import Path
from unittest import mock

import autonomo
from agents.base_agent import BaseAgent, AgentError
from agents.team import Team, parse_veredicto
from llm_client import LLMClient, LLMError
from tools import code_executor


class Pruebas(unittest.TestCase):
    def setUp(self):
        p = mock.patch("time.sleep"); p.start(); self.addCleanup(p.stop)

    def test_veredicto(self):
        self.assertFalse(parse_veredicto("NO APROBADO"))
        self.assertFalse(parse_veredicto('{"aprobado": false}'))
        self.assertTrue(parse_veredicto('{"aprobado": true, "comentario": ""}'))

    def test_no_acepta_resultado_inventado(self):
        replies = iter(['Action: f\nAction Input: {"x": "1"}\nObservation: 999\nFinal Answer: 999',
                        "Final Answer: real"])
        calls = []
        a = BaseAgent("a", "s", {"f": lambda x: calls.append(x) or "ok"},
                      [{"name": "f", "description": "d", "parameters": {"x": {}}}],
                      llm_call=lambda p: next(replies))
        self.assertEqual(a.run("t"), "real")
        self.assertEqual(calls, ["1"])

    def test_formato_del_buscador(self):
        prompt = Team(lambda p: "").researcher._build_prompt("t")
        self.assertIn('{"query": "..."}', prompt)
        self.assertNotIn('{"code"', prompt)

    def test_limite_de_pasos(self):
        a = BaseAgent("a", "s", {"f": str}, [], max_steps=2, llm_call=lambda p: "nada")
        with self.assertRaises(AgentError):
            a.run("t")

    def test_modelo_caido_conserva_tarea(self):
        def caido(p):
            raise LLMError("429")
        with tempfile.TemporaryDirectory() as d:
            f = Path(d) / "p.json"
            f.write_text(json.dumps(["importante"]))
            with mock.patch.object(autonomo, "TAREAS_FILE", f):
                autonomo.procesar_tareas(Team(caido))
                self.assertEqual(autonomo.cargar_tareas(), ["importante"])

    def test_no_borra_tareas_nuevas(self):
        with tempfile.TemporaryDirectory() as d:
            f = Path(d) / "p.json"
            f.write_text(json.dumps(["a"]))
            team = mock.Mock()
            team.run.side_effect = lambda t: f.write_text(json.dumps(["a", "b"])) and "ok"
            with mock.patch.object(autonomo, "TAREAS_FILE", f), \
                 mock.patch.object(autonomo, "RESULTADOS_DIR", Path(d) / "r"):
                autonomo.procesar_tareas(team)
                self.assertEqual(autonomo.cargar_tareas(), ["b"])

    def test_clave_incorrecta_no_reintenta(self):
        r = mock.Mock(status_code=401, text="no")
        with mock.patch("requests.post", return_value=r) as post:
            with self.assertRaises(LLMError):
                LLMClient(api_key="x").chat("hola")
        self.assertEqual(post.call_count, 1)

    def test_sin_docker_no_ejecuta(self):
        with mock.patch("shutil.which", return_value=None), mock.patch.dict(os.environ, {}, clear=True):
            self.assertFalse(code_executor.execute_python_code("print(1)")["success"])

    def test_sin_aislar_no_hereda_clave(self):
        env = {"PERMITIR_EJECUCION_SIN_AISLAR": "1", "GROQ_API_KEY": "secreta"}
        with mock.patch("shutil.which", return_value=None), mock.patch.dict(os.environ, env):
            r = code_executor.execute_python_code("import os;print(os.environ.get('GROQ_API_KEY'))")
        self.assertEqual(r["output"], "None")


if __name__ == "__main__":
    unittest.main()
