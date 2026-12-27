"""Offline regression tests. All participants and timestamps here are synthetic."""

import csv
import json
import random
import tempfile
import threading
import unittest
from http.client import HTTPConnection
from pathlib import Path

from app import Handler, ThreadingHTTPServer
from eliza import Eliza, reflect
from room import Room


class ConversationTests(unittest.TestCase):
    def setUp(self):
        self.bot = Eliza(random.Random(4))

    def test_reflection(self):
        self.assertEqual(reflect("I'm missing my friends"), "you're missing your friends")
        self.assertEqual(reflect("I am worried about myself"), "you are worried about yourself")

    def test_recall_across_topics(self):
        for message in ["My name is Ashkan", "I live in Shiraz", "I study CS", "I love playing football"]:
            self.bot.reply(message)
        facts = self.bot.reply("What do you remember about me?")
        for value in ["Ashkan", "Shiraz", "CS", "football"]:
            self.assertIn(value, facts)
        self.assertIn("Ashkan", self.bot.reply("What's my name?"))
        self.assertNotIn("Ashkan", Eliza().reply("What's my name?"))

    def test_names_and_moods(self):
        self.bot.reply("Hey! I’m Ashkan")
        self.bot.reply("I'm Tired")
        self.assertEqual(self.bot.name, "Ashkan")
        self.bot.reply("Call me Oli")
        self.assertEqual(self.bot.name, "Oli")

    def test_earlier_topic(self):
        self.bot.reply("My exams are soon")
        self.bot.reply("I like music")
        self.bot.reply("xyzzy")
        self.assertIn("exams", self.bot.reply("plugh"))

    def test_repeats_and_edge_cases(self):
        first = self.bot.reply("hello")
        self.assertNotEqual(first, self.bot.reply("HELLO!"))
        for text in ["...", "😅", "hey", "I feel {detail}", "<b>hello</b>", "x"*500, "are you an AI?"]:
            self.assertTrue(self.bot.reply(text))

    def test_simple_addition(self):
        self.assertIn("23", self.bot.reply("What is 11 + 12?"))


class StudyTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.path = Path(self.temp.name) / "results.csv"
        self.now = 20
        self.room = Room(study=True, results=self.path, clock=lambda: self.now)

    def test_no_early_vote(self):
        self.room.act("guest", "start")
        self.now += 179
        self.assertEqual(self.room.state("guest")["seconds"], 1)
        with self.assertRaises(ValueError):
            self.room.act("guest", "vote", guess="Bot")
        self.now += 1
        self.assertEqual(self.room.state("guest")["phase"], "vote")
        with self.assertRaises(ValueError):
            self.room.act("guest", "send", "late")

    def test_six_rounds_csv_and_privacy(self):
        r = self.room
        keys = set()
        for i in range(6):
            keys.add(r.guest_key)
            r.act("guest", "start")
            r.act("guest", "send", "private transcript")
            self.now += 180
            r.act("guest", "vote", "=for testing", "Human")
            self.assertEqual(r.state("guest")["messages"], [])
            with self.assertRaises(ValueError):
                r.act("guest", "vote", guess="Human")
            r.act("host", "next")
        self.assertEqual(len(keys), 6)
        with self.path.open(encoding="utf-8") as file:
            data = list(csv.DictReader(file))
        self.assertEqual(len(data), 6)
        self.assertEqual(sum(row["Partner"] == "Human" for row in data), 3)
        self.assertEqual(sum(row["Correct"] == "Yes" for row in data), 3)
        self.assertEqual(data[0]["Reason"], "'=for testing")
        self.assertNotIn("private transcript", self.path.read_text())

    def test_both_partners_have_the_same_greeting_and_fields(self):
        states = []
        for partner in ["Human", "Bot"]:
            r = Room(study=True, clock=lambda: self.now)
            r.partner = partner
            r.act("guest", "start")
            state = r.state("guest")
            for msg in state["messages"]:
                msg = msg.copy()
                self.assertEqual(msg["text"], "hey 👋")
            self.assertFalse({"partner", "results", "guest", "link"} & state.keys())
            states.append(set(state))
        self.assertEqual(*states)

    def test_host_and_bot_controls(self):
        r = self.room
        r.partner = "Human"
        r.act("guest", "start")
        r.act("host", "typing")
        self.assertTrue(r.state("guest")["typing"])
        r.act("host", "send", "hello there")
        self.assertFalse(r.state("guest")["typing"])
        self.assertEqual(r.state("guest")["messages"][-1]["text"], "hello there")
        r.partner = "Bot"
        with self.assertRaises(ValueError):
            r.act("host", "send", "no")

    def test_typing_and_quick_messages(self):
        r = self.room
        r.partner = "Bot"
        r.act("guest", "start")
        r.act("guest", "send", "my name is Sam")
        r.act("guest", "send", "what's my name?")
        self.now += 2
        self.assertTrue(r.state("guest")["typing"])
        self.now += 5
        self.assertIn("Sam", r.state("guest")["messages"][-1]["text"])

    def test_practice_reset(self):
        r = Room()
        r.act("guest", "send", "call me Lily")
        r.act("guest", "new")
        self.assertEqual(len(r.messages), 2)
        self.assertFalse(r.pending)
        self.assertFalse(r.bot.name)

    def test_http_permissions_and_round_trip(self):
        server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        server.room, server.lock = self.room, threading.Lock()
        server.host_key = "private"
        server.guest_base = "http://127.0.0.1"
        threading.Thread(target=server.serve_forever, daemon=True).start()
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)

        def post(key, **data):
            client = HTTPConnection(*server.server_address, timeout=3)
            client.request("POST", "/chat", json.dumps(data),
                           {"X-Session": key, "Content-Type": "application/json"})
            res = client.getresponse()
            result = res.status, json.loads(res.read())
            client.close()
            return result

        for path in ["/", "/chat.js", "/alex.svg", "/style.css", "/pattern.svg", "/fonts/DMSans_400Regular.ttf", "/results.csv"]:
            client = HTTPConnection(*server.server_address, timeout=3)
            client.request("GET", path)
            res = client.getresponse()
            self.assertEqual(res.status, 404 if path == "/results.csv" else 200)
            res.read()
            client.close()
        key = post("private")[1]["link"].split("#")[1]
        self.assertEqual(post("")[0], 403)
        self.assertFalse(post(key, action="start")[1]["host"])
        self.assertEqual(post(key, action="next")[0], 409)
        self.assertEqual(post(key, action="send", text="Hello!")[0], 200)
        self.assertEqual(post("private")[1]["messages"][-1]["text"], "Hello!")
        self.now += 180
        self.assertEqual(post(key, action="vote", guess="Human")[0], 200)
        self.assertEqual(post("private", action="next")[0], 200)
        self.assertEqual(post(key)[0], 403)


if __name__ == "__main__":
    unittest.main()
