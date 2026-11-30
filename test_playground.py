"""Tests for the playground engine and the web server (Week 5 add-on)."""
import http.client
import json
import os
import re
import socket
import sys
import threading
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "src"))
from playground import run_pipeline, MAX_OUTPUT_LINES        # noqa: E402
from server import make_server, MAX_BODY                      # noqa: E402


class Engine(unittest.TestCase):
    def test_valid_program_passes_every_stage(self):
        r = run_pipeline("weka umri = kumi na tano\nandika \"Umri ni\", umri + 1\n")
        self.assertTrue(r["ok"])
        self.assertEqual(list(r["stages"].values()), ["ok"] * 4)
        self.assertEqual(r["output"], ["Umri ni 16"])
        self.assertIsNone(r["error"])

    def test_tokens_ast_and_variables_are_returned(self):
        r = run_pipeline("weka umri = kumi na tano\n")
        self.assertEqual(r["tokens"][3]["type"], "NUMBER_WORD")
        self.assertEqual(r["tokens"][3]["value"], 15)
        self.assertTrue(r["ast"].startswith("Program"))
        self.assertEqual(r["symbols"], [{"name": "umri", "type": "number", "line": 1}])
        self.assertEqual(r["variables"], [{"name": "umri", "value": "15"}])

    def test_loop_variable_is_listed_by_the_checker(self):
        r = run_pipeline("kwa i kutoka 1 hadi 2 basi andika i mwisho")
        self.assertEqual(r["symbols"], [{"name": "i", "type": "number", "line": 1}])

    def test_each_error_stage_is_reported_and_later_stages_are_skipped(self):
        cases = [
            ("weka @a = 1", "lexer", ["error", "skipped", "skipped", "skipped"]),
            ("weka a 1", "parser", ["ok", "error", "skipped", "skipped"]),
            ("andika x", "semantic", ["ok", "ok", "error", "skipped"]),
            ("andika 1 / 0", "interpreter", ["ok", "ok", "ok", "error"]),
        ]
        for source, stage, states in cases:
            with self.subTest(stage=stage):
                r = run_pipeline(source)
                self.assertFalse(r["ok"])
                self.assertEqual(r["error"]["stage"], stage)
                self.assertEqual(list(r["stages"].values()), states)
                self.assertTrue(r["error"]["sw"].startswith("Kosa"))
                self.assertTrue(r["error"]["en"])

    def test_output_before_a_runtime_error_is_kept(self):
        r = run_pipeline('andika "kwanza"\nandika 1 / 0')
        self.assertEqual(r["output"], ["kwanza"])
        self.assertEqual(r["error"]["stage"], "interpreter")

    def test_long_output_is_cut(self):
        r = run_pipeline("rudia 2000 mara andika 1 mwisho")
        self.assertTrue(r["ok"])
        self.assertEqual(len(r["output"]), MAX_OUTPUT_LINES)
        self.assertTrue(r["truncated"])

    def test_endless_loop_is_stopped(self):
        r = run_pipeline("wakati kweli basi mwisho", max_steps=500)
        self.assertEqual(r["error"]["stage"], "interpreter")
        self.assertIn("kutokuisha", r["error"]["sw"])

    def test_very_deep_nesting_gives_an_error_instead_of_crashing(self):
        r = run_pipeline("andika " + "(" * 3000 + "1" + ")" * 3000)
        self.assertFalse(r["ok"])
        self.assertIsNotNone(r["error"])

    def test_result_can_be_turned_into_json(self):
        json.dumps(run_pipeline('andika "Habari", 3.5, kweli'))


class Server(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = make_server("127.0.0.1", 0, quiet=True)
        cls.port = cls.server.server_address[1]
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()
        cls.thread.join(timeout=5)

    def request(self, method, path, body=None, raw=False):
        conn = http.client.HTTPConnection("127.0.0.1", self.port, timeout=10)
        headers = {"Content-Type": "application/json"} if body is not None else {}
        conn.request(method, path, body=body, headers=headers)
        response = conn.getresponse()
        data = response.read()
        conn.close()
        return response.status, (data if raw else json.loads(data))

    def test_home_page_is_served(self):
        status, body = self.request("GET", "/", raw=True)
        self.assertEqual(status, 200)
        self.assertIn(b"NDOVU Playground", body)

    def test_examples_are_listed(self):
        status, items = self.request("GET", "/api/examples")
        self.assertEqual(status, 200)
        kinds = [i["kind"] for i in items]
        self.assertEqual(kinds.count("valid"), 10)
        self.assertGreaterEqual(kinds.count("invalid"), 19)

    def test_run_a_valid_program(self):
        body = json.dumps({"source": 'andika 1 + 2 * 3'})
        status, result = self.request("POST", "/api/run", body)
        self.assertEqual(status, 200)
        self.assertTrue(result["ok"])
        self.assertEqual(result["output"], ["7"])

    def test_run_an_invalid_program_still_answers_200_with_the_error(self):
        status, result = self.request("POST", "/api/run", json.dumps({"source": "andika x"}))
        self.assertEqual(status, 200)
        self.assertEqual(result["error"]["stage"], "semantic")

    def test_bad_json_is_rejected(self):
        status, result = self.request("POST", "/api/run", "not json")
        self.assertEqual(status, 400)

    def test_missing_source_is_rejected(self):
        self.assertEqual(self.request("POST", "/api/run", json.dumps({"code": "x"}))[0], 400)
        self.assertEqual(self.request("POST", "/api/run", json.dumps({"source": 5}))[0], 400)

    def test_unknown_paths_give_404(self):
        self.assertEqual(self.request("GET", "/nothing")[0], 404)
        self.assertEqual(self.request("POST", "/api/other", "{}")[0], 404)

    def test_a_huge_request_is_refused_before_it_is_read(self):
        with socket.create_connection(("127.0.0.1", self.port), timeout=10) as sock:
            sock.sendall((f"POST /api/run HTTP/1.1\r\nHost: x\r\nContent-Type: application/json\r\n"
                          f"Content-Length: {MAX_BODY + 1}\r\n\r\n").encode())
            reply = sock.recv(4096).decode()
        self.assertTrue(reply.startswith("HTTP/1.0 413") or reply.startswith("HTTP/1.1 413"))


class WebPage(unittest.TestCase):
    """The page also runs with VS Code's Go Live, using a list of examples and source files."""

    def page(self):
        with open(os.path.join(ROOT, "web", "index.html"), encoding="utf-8") as f:
            return f.read()

    def test_go_live_example_list_matches_the_examples_folder(self):
        listed = json.loads(re.search(r"const BUILTIN_EXAMPLES = (\{.*?\});", self.page(), re.S).group(1))
        for kind in ("valid", "invalid"):
            folder = os.path.join(ROOT, "examples", kind)
            names = sorted(f[:-6] for f in os.listdir(folder) if f.endswith(".ndovu"))
            self.assertEqual(listed[kind], names)

    def test_page_loads_every_source_file_the_playground_needs(self):
        files = re.findall(r'"(\w+)"', re.search(r"const SRC_FILES = \[(.*?)\];", self.page()).group(1))
        for name in files:
            self.assertTrue(os.path.exists(os.path.join(ROOT, "src", name + ".py")), name)
        for name in files:
            with open(os.path.join(ROOT, "src", name + ".py"), encoding="utf-8") as f:
                for module in re.findall(r"^(?:from|import) (lexer|parser|semantic|interpreter|playground)\b",
                                         f.read(), re.M):
                    self.assertIn(module, files, f"{name}.py needs {module}.py")

    def test_project_root_page_opens_the_playground(self):
        with open(os.path.join(ROOT, "index.html"), encoding="utf-8") as f:
            self.assertIn("web/index.html", f.read())


if __name__ == "__main__":
    unittest.main()
