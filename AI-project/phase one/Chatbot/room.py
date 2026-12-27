"""One private conversation at a time. The server owns the clock and the answer key."""

import csv
import math
import random
import secrets
import time
from pathlib import Path

from eliza import Eliza

RESULTS = Path(__file__).with_name("results.csv")
DURATION = 180


def safe_cell(value):
    # Keep participant text literal when a CSV is opened in a spreadsheet.
    value = " ".join(value.split())
    return "'" + value if value.startswith(("=", "+", "-", "@")) else value


class Room:
    def __init__(self, study=False, results=RESULTS, clock=time.monotonic):
        self.study, self.results, self.clock = study, results, clock
        self.assignments = []
        self.rows = []
        self.session = secrets.token_hex(3)
        self.next_round()

    def next_round(self):
        if not self.assignments:
            self.assignments = ["Human", "Bot"] * 3
            random.shuffle(self.assignments)
        self.partner = self.assignments.pop() if self.study else "Bot"
        self.guest_key = secrets.token_urlsafe(18)
        self.bot = Eliza()
        self.messages = []
        self.phase = "ready" if self.study else "chat"
        self.deadline = None
        self.typing_until = {"guest": 0, "host": 0}
        self.pending = []
        self.think_at = self.reply_at = None
        self.answer = ""
        if not self.study:
            self.add("host", "hey 👋")
            self.add("host", "how’s your day going?")

    def add(self, sender, text):
        self.messages.append({"sender": sender, "text": text, "time": int(time.time() * 1000)})
        self.typing_until[sender] = 0

    def tick(self):
        now = self.clock()
        if self.phase != "chat":
            return
        if self.deadline and now >= self.deadline:
            self.phase = "vote"
            return
        # A burst of short messages gets a single response, after a reading pause.
        if self.think_at and now >= self.think_at:
            answers = [self.bot.reply(line) for line in self.pending]
            self.answer = answers[-1]
            self.pending.clear()
            self.think_at = None
            self.reply_at = now + min(4.0, 0.55 + len(self.answer) * random.uniform(.022, .047))
            self.typing_until["host"] = self.reply_at
        if self.reply_at and now >= self.reply_at:
            self.add("host", self.answer)
            self.reply_at = None

    def act(self, role, action, text="", guess=""):
        self.tick()
        text = text.strip()
        if action == "start" and self.phase == "ready" and role == "guest":
            self.phase = "chat"
            self.deadline = self.clock() + DURATION
            self.add("host", "hey 👋")
        elif action == "new" and not self.study:
            self.next_round()
        elif action == "next" and self.phase == "done" and role == "host":
            self.next_round()
        elif action == "vote" and self.phase == "vote" and role == "guest":
            if guess not in ("Human", "Bot") or len(text) > 300:
                raise ValueError("Choose Human or Bot and keep the reason under 301 characters.")
            self.record(guess, text)
            self.phase = "done"
            self.messages.clear()
            self.bot = None
            self.pending.clear()
            self.answer = ""
        elif action in ("send", "typing") and self.phase == "chat":
            if role == "host" and self.partner != "Human":
                raise ValueError("The partner for this round is automatic.")
            if action == "typing":
                self.typing_until[role] = self.clock() + 2.2
                return
            if not 1 <= len(text) <= 500:
                raise ValueError("Send between 1 and 500 characters.")
            self.add(role, text)
            if self.partner == "Bot":
                self.pending.append(text)
                self.think_at = self.clock() + random.uniform(.55, 1.05)
                self.reply_at = None
                self.typing_until["host"] = 0
        else:
            raise ValueError("That action is unavailable in this round.")

    def record(self, guess, reason):
        row = [self.session, f"P{len(self.rows)+1:02}", self.partner, guess,
               "Yes" if self.partner == guess else "No", DURATION, safe_cell(reason)]
        with self.results.open("a", encoding="utf-8", newline="") as stream:
            out = csv.writer(stream)
            if stream.tell() == 0:
                out.writerow(["Session", "Participant", "Partner", "Guess", "Correct", "Seconds", "Reason"])
            out.writerow(row)
        self.rows.append(row)

    def state(self, role):
        self.tick()
        other = "host" if role == "guest" else "guest"
        seconds = max(0, math.ceil(self.deadline - self.clock())) if self.deadline else DURATION
        state = dict(phase=self.phase, study=self.study, host=role == "host",
                     seconds=seconds, messages=self.messages.copy(),
                     typing=self.phase == "chat" and self.typing_until[other] > self.clock())
        if role == "host":
            state.update(partner=self.partner, results=self.rows.copy(), guest=self.guest_key)
        return state
