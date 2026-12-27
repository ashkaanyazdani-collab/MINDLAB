"""One session of ELIZA. A rule chooses a reply, never a language model."""

import json
import random
import re
from collections import deque
from pathlib import Path

SCRIPT = json.loads(Path(__file__).with_name("dialogue.json").read_text(encoding="utf-8"))
TOPICS = [(name, re.compile(r"\b(?:" + entry["pattern"] + r")\b", re.I))
          for name, entry in SCRIPT["topics"].items()]
RULES = [(re.compile(pattern, re.I), replies) for pattern, replies in SCRIPT["rules"]]

# Simultaneous substitutions avoid turning "my" into "your" and back again.
MIRROR = {"i": "you", "me": "you", "my": "your", "mine": "yours", "myself": "yourself",
          "i'm": "you're", "i've": "you've", "i'll": "you'll", "i'd": "you'd",
          "am": "are", "was": "were", "your": "my", "yours": "mine"}


def reflect(phrase):
    """Turn a short first-person phrase into the other side of a conversation."""
    return re.sub(r"[\w']+", lambda m: MIRROR.get(m[0].lower(), m[0]), phrase)


class Eliza:
    def __init__(self, rng=None):
        self.rng = rng or random.Random()
        self.name = ""
        self.city = ""
        self.subject = ""
        self.interests = []
        self.topics = []
        self.recent = deque(maxlen=10)
        self.previous = self.last_message = self.last_reply = ""
        self.misses = 0

    def choose(self, lines, **values):
        options = [line.format(**values) for line in lines]
        fresh = [line for line in options if line not in self.recent]
        answer = self.rng.choice(fresh or options)
        self.recent.append(answer)
        return answer

    def recall(self):
        facts = []
        if self.name:
            facts.append(f"your name's {self.name}")
        if self.city:
            facts.append(f"you're from {self.city}")
        if self.subject:
            facts.append(f"you study {self.subject}")
        if self.interests:
            facts.append(f"you like {self.interests[-1]}")
        if facts:
            return ", and ".join(facts)
        if self.topics:
            return f"we talked about {self.topics[-1]}"
        return "not much yet. tell me one thing i should remember?"

    def reply(self, message):
        text = " ".join(message.replace("’", "'").split()).strip(" .!?…")
        if not text:
            return "you lost me for a second there 😅"
        query = text.lower()
        if query == self.previous:
            self.last_reply = self.choose(SCRIPT["again"])
            return self.last_reply
        self.last_message = self.previous
        self.previous = query
        self.misses += 1
        response = self.match(text)
        if response:
            self.misses = 0
        self.last_reply = response or self.fallback(text)
        return self.last_reply

    def small_talk(self, text):
        last = self.last_reply.lower()
        if re.fullmatch(r"(?:no (?:particular |real )?reason|just because|no reason really|just felt like it)", text, re.I):
            return self.choose(["fair enough :)", "yeah, sometimes you just feel like it"])
        if re.fullmatch(r"(?:no thanks|rather not|i don't wanna talk about it|i don't want to talk about it)", text, re.I):
            return "of course. we can leave it there"
        if "pick a movie" in last and re.search(r"^(?:(?:what|which)(?: movie| film| one| genre| kind)?|like what|any ideas|(?:have you )?(?:decided|picked)(?: yet)?)$", text, re.I):
            return "maybe Knives Out. i’m in the mood for a mystery. seen it?"
        if "seen it?" in last or "seen knives out?" in last:
            if re.match(r"^(?:no|nah|nope|not yet|i haven't)\b", text, re.I):
                return "i’ll keep quiet about the ending then 😅"
            if re.match(r"^(?:yes|yeah|yep|i have|i did)\b", text, re.I):
                return "did you figure it out before the reveal?"
        if "long day or a late night" in last and re.fullmatch(r"(?:a )?(?:long day|late night|both)", text, re.I):
            return "oof, both? that’s rough 😅 hope you get some sleep soon" if text.lower() == "both" else "hope you get some time to rest"
        return None

    def match(self, text):
        def find(pattern):
            return re.search(pattern, text, re.I)

        if find(r"\b(?:what(?:'s| is| was) my name|remember my name|who am i)\b"):
            return f"{self.name}, right?" if self.name else "i don’t think i caught your name yet"
        if find(r"^what (?:did i (?:just )?say|was my (?:last|previous) message)$"):
            return f"you said “{self.last_message}”" if self.last_message else "this is your first message"
        if find(r"what (?:do you (?:remember|know) about me|did i tell you)|remember me"):
            return self.recall()
        if find(r"where (?:am i|do i come) from|where do i live"):
            return f"{self.city}!" if self.city else "i’m not sure, where are you from?"
        if find(r"what (?:do i study|is my major)"):
            return self.subject or "i don’t know yet. what’s your major?"
        if find(r"what (?:do i (?:like|love)|are my hobbies)"):
            return self.interests[-1] if self.interests else "i’d be guessing. what are you into?"
        if find(r"what (?:were we|we were) (?:saying|talking about)|last topic"):
            return f"we were talking about {self.topics[-1]}" if self.topics else "just getting started i think"
        if answer := self.small_talk(text):
            return answer
        # Separate the return question before extracting facts from the first clause.
        back = re.search(r"(?:^|[,.!?;…]+\s*|\s+)(?:(?:and |how about |what about )(?:you|u)|wbu|hbu)$|(?:^|[,.!?;…]+\s*)(?:you|u)$", text, re.I)
        if not back and find(r"^(?:chillin'?g?|not much|good|fine|okay|not bad|just chilling|nothing much) (?:you|u)$"):
            back = find(r" (?:you|u)$")
        if back:
            text = text[:back.start()].strip(" ,.!?")
            if not text and "up to" in self.last_reply:
                return "i’m trying to pick a movie. any suggestions?"
            if re.fullmatch(r"(?:(?:i am|i'm|doing|pretty) )?(?:good|fine|great|okay|ok|well|not bad|alright)(?:,? thanks)?", text, re.I):
                return "pretty good :) finally have a bit of time to myself"
        if re.search(r"^(?:(?:not much|nothing much)[, ]+)?(?:(?:i am |i'm )?just )?(?:not much|nothing much|chillin'?g?|relaxing|hanging out|taking it easy|doing nothing)(?: at home)?$", text, re.I):
            if back:
                return "i’m trying to pick a movie. i’ve spent 20 minutes just scrolling lol"
            return self.choose(["sounds pretty nice honestly", "yeah, a quiet day sounds good"])
        name = find(r"(?:^|\b)(?:my name(?:'s| is)|call me) ([^\W\d_][\w'-]{0,29})\b")
        if not name:
            name = re.fullmatch(r"(?:(?:[Hh]i|[Hh]ey)[,!]? )?(?:I'm|I am|i'm|im) ([A-Z][a-z]{1,23})", text)
        if name and name[1].lower() not in SCRIPT["not_names"]:
            self.name = name[1].capitalize()
            if back:
                return f"i’m Alex :) nice to meet you, {self.name}"
            return f"nice to meet you, {self.name} :) what are you up to?"
        if match := find(r"\bi(?:(?:'m| am) from| live in) (.{2,40}?)(?:[,.!]| and |$)"):
            self.city = match[1].title()
            if back:
                return "i keep my location private here, but i’d love to hear about your city"
            return f"what’s one place in {self.city} i’d have to visit?"
        if match := find(r"^i(?:'m| am) studying (?!for |at |with |now)(.{2,48}?)(?:[,.!]| at |$)"):
            self.subject = match[1]
            if back:
                return "computer science for me. i like the coding part best"
            return f"how’s {self.subject} going? do you enjoy it?"
        if match := find(r"\b(?:i study|my major is|i major in) (.{2,48}?)(?:[,.!]| at |$)"):
            self.subject = match[1]
            if back:
                return "computer science for me. i like the coding part best"
            return f"what made you pick {self.subject}?"
        topic = next((name for name, pattern in TOPICS if pattern.search(text)), None)
        if topic and (not self.topics or self.topics[-1] != topic):
            self.topics.append(topic)
        if like := find(r"^i (?:really )?(?:like|love|enjoy) (?!you\b|to |my )(.{2,48})$"):
            self.interests.append(like[1])
            if not topic and not back:
                return f"how did you get into {like[1]}?"
        if back:
            if find(r"\b(?:not good|not great|not okay|not fine|sad|awful)\b"):
                return "i’m doing okay. sorry it’s been rough for you"
            if topic or (not text and self.topics):
                return SCRIPT["topics"][topic or self.topics[-1]]["self"]
            if find(r"\b(?:tired|exhausted|sleepy)\b"):
                return "a little sleepy too. long day?"
            if self.interests and find(r"^i (?:really )?(?:like|love|enjoy) "):
                return "i like long walks with headphones on. helps me clear my head"
            return "just taking a break. i’m trying to pick a movie"
        if find(r"^(?:what (?:do you think|about)|how do you feel) (?:about |of )?") and topic:
            return SCRIPT["topics"][topic]["self"]
        if topic == "exams" and find(r"\b(?:worried|nervous|stressed|scared|anxious)\b"):
            return self.choose(["is it the material or the time pressure that worries you?",
                                "exams can be rough. how much time do you have left?"])
        for pattern, choices in RULES:
            if match := pattern.search(text):
                return self.choose(choices, detail=reflect(match[1]) if match.groups() else "")
        if topic:
            return self.choose(SCRIPT["topics"][topic]["replies"])
        if find(r"^(?:hi+|hey+|hello+|yo|sup)\b"):
            return f"hey {self.name}!" if self.name else self.choose(SCRIPT["greetings"])
        if find(r"(?:😂|🤣|😆|haha|lmao|lol)"):
            return self.choose(["hahaha", "😂 okay fair", "glad you get it lol"])
        return None

    def fallback(self, text):
        if re.fullmatch(r"(?:what(?:'s| is) )?(\d{1,5})\s*\+\s*(\d{1,5})", text, re.I):
            left, right = re.findall(r"\d+", text)
            return f"{int(left) + int(right)}. are we doing a math quiz now? 😄"
        if self.misses % 2 == 0:
            if len(self.topics) >= 2:
                return self.choose(SCRIPT["callback"], topic=self.topics[-2])
            return self.choose(["i think i missed something there", "wait, what do you mean?"])
        if re.match(r"^(what|where|why|when|who|can|how|do|is|are|which)\b", text, re.I):
            return self.choose(SCRIPT["questions"])
        if 2 <= len(text.split()) <= 7 and re.search(r"\b(?:my|i|me)\b", text, re.I):
            return self.choose(SCRIPT["reflections"], detail=reflect(text))
        return self.choose(["hmm, i’m not sure i follow", "what do you mean by that?", "oh, tell me more"])
