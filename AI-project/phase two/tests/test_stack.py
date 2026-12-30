"""Exercise an independent Compose project without touching the developer's data."""
import json
import os
import socket
import subprocess
import unittest
import uuid
from http.cookiejar import CookieJar
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import HTTPCookieProcessor, ProxyHandler, Request, build_opener

ROOT = Path(__file__).resolve().parents[1]


def browser():
    return build_opener(ProxyHandler({}), HTTPCookieProcessor(CookieJar()))


class StackTest(unittest.TestCase):
    def compose(self, *args):
        subprocess.run(
            ["docker", "compose", "-p", self.project, *args],
            cwd=ROOT, env=self.env, check=True, timeout=600,
        )

    def request(self, client, path, body=None):
        data = None if body is None else json.dumps(body).encode()
        request = Request(self.url + path, data, {"Content-Type": "application/json"},
                          method="GET" if data is None else "PUT")
        with client.open(request, timeout=10) as response:
            if response.headers.get_content_type() == "application/json":
                return json.load(response)
            return response.read().decode()

    def test_start_isolation_and_restart(self):
        with socket.socket() as sock:
            sock.bind(("127.0.0.1", 0))
            port = sock.getsockname()[1]
        self.url = f"http://127.0.0.1:{port}"
        self.env = dict(os.environ, PORT=str(port), COOKIE_SECURE="false")
        self.project = "practice-test-" + uuid.uuid4().hex[:12]
        print("Test project", self.project, flush=True)
        self.addCleanup(self.compose, "down")
        self.compose("up", "--build", "--wait")
        first, second = browser(), browser()
        self.assertIn('id="grid"', self.request(first, "/"))
        self.assertIn("/api/move", self.request(first, "/grid.js"))
        self.assertIn("#grid", self.request(first, "/style.css"))
        self.assertEqual(self.request(first, "/health"), {"status": "ok"})
        self.assertEqual(self.request(first, "/ready"), {"status": "ready"})
        with self.assertRaises(HTTPError) as error:
            self.request(first, "/api/move", {"cell": 0})
        self.assertEqual(error.exception.code, 401)
        self.assertEqual(self.request(first, "/api/board"), {"cell": None})
        self.assertEqual(self.request(first, "/api/move", {"cell": 0}), {"cell": 0})
        self.assertEqual(self.request(second, "/api/board"), {"cell": None})
        self.request(second, "/api/move", {"cell": 24})
        for invalid in [-1, 25, True, "2"]:
            with self.assertRaises(HTTPError) as error:
                self.request(first, "/api/move", {"cell": invalid})
            self.assertEqual(error.exception.code, 422)
        for attempt in range(2):
            if attempt:
                self.compose("down")
                self.compose("up", "--wait")
            self.assertEqual(self.request(first, "/api/board"), {"cell": 0})
            self.assertEqual(self.request(second, "/api/board"), {"cell": 24})


if __name__ == "__main__":
    unittest.main()
