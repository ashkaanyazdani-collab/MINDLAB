import random
import unittest
from eliza import Eliza


class SmallTalkTests(unittest.TestCase):
    def test_return_question(self):
        for seed in range(20):
            bot = Eliza(random.Random(seed))
            bot.reply("Hi")
            self.assertIn("movie", bot.reply("Not much, just chilling. You?"))
            self.assertIn("Knives Out", bot.reply("What movie?"))
            self.assertIn("ending", bot.reply("Nope"))

    def test_no_pivot(self):
        bot = Eliza()
        bot.reply("Not much, just chilling. You?")
        self.assertNotIn("?", bot.reply("No particular reason"))

    def test_topic_and_memory(self):
        bot = Eliza()
        self.assertIn("computer science", bot.reply("I study CS. You?"))
        self.assertEqual(bot.reply("What do I study?"), "CS")
        self.assertIn("mellow", bot.reply("I like music, wbu?"))
        self.assertEqual(bot.interests[-1], "music")

    def test_near_misses(self):
        bot = Eliza()
        self.assertNotIn("movie", bot.reply("I love you"))
        self.assertIn("movie", bot.reply("Just chilling. hbu?"))
        self.assertNotIn("Knives Out", bot.reply("What do you study?"))
        self.assertIn("rough", bot.reply("Not good, you?"))

    def test_informal_variants(self):
        for phrase in ("Nothing much, and you?", "Chilling you?", "Just relaxing. U?", "Not much wbu"):
            self.assertIn("movie", Eliza().reply(phrase))
