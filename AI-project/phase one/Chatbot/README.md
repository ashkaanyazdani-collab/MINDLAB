# Relay · MINDLAB

**Phase one · Shiraz University · Artificial Intelligence**

Relay puts a rule-based English chatbot and a hidden teammate behind the same conversation screen. Both use the name Alex, the same landscape avatar, typing indicator, message layout and initial greeting. A three-minute round ends with a private vote.

## Blind-test results

See the [six recorded rounds and analysis](study/README.md). New votes go to a separate local file.

## Try it

Extract the ZIP first. Open a terminal in the folder containing this README and app.py. Use Python 3.11 or newer. The entire app runs locally using the standard library. The browser handles the interface.

| What you want | Windows | macOS or Linux |
| --- | --- | --- |
| Practice with ELIZA | Double-click **Start-Relay.bat** or run `py app.py` | `python3 app.py` |
| Run a local study | Double-click **Start-Study.bat** or run `py app.py --study` | `python3 app.py --study` |
| Use a second device on trusted Wi-Fi | `py app.py --study --lan` | `python3 app.py --study --lan` |

Keep the terminal open. If the browser does not open, copy the printed link. Stop the server with Ctrl+C. Add `--port 0` to choose an available port or `--no-browser` to skip automatic launch. Opening the HTML file on its own will not start the Python engine.

### A short conversation to try

Send one message at a time. Wait for Alex at each step.

1. My name is Sam.
2. I study computer science.
3. I am nervous about my exams.
4. I love music.
5. What do you remember about me?
6. What was my last message?

Try “I feel like my friends don't understand me” for pronoun reflection. Open the three-dot menu in practice mode and choose **New chat** to clear the session. Press Enter to send, Shift+Enter for another line. Use the magnifier to jump between matching messages, the moon for dark mode, and the smiley to add emoji. Sound is optional and starts muted.

## Run the blind test

1. Recruit at least six people outside your team. Get their agreement to chat with either a person or a program. Ask them to avoid identifying details. Use an alias.
2. Start **one** study server. The first page is private. The host can see the assigned partner, participant link and previous results. Never give the participant the host link or a view of the host screen.
3. For a rehearsal use **Open participant window**. For a real human round, use two devices with `--study --lan`. Keep the host out of sight and send only the **participant link** to the other device. Both devices must be on the same trusted private network. The link uses ordinary HTTP. Never expose this classroom server to the internet. Use the same device setup for both conditions.
4. The participant presses **Start chat**. The first “hey 👋” comes from the app in both conditions. In a Human round, reply in the host window. In a Bot round, the host can watch but cannot send. Avoid giving hints.
5. When the server reaches 180 seconds, sending stops. The participant chooses Human or Bot and can enter a short reason. They can look back before submitting. Their guess is kept separate from the answer key.
6. Click **Next participant** and use the fresh link. The server shuffles three Human and three Bot assignments per block of six. Keep it running across the six rounds. Restarting starts a new block and a new session ID. Do not mix practice runs with real data.
7. Debrief participants after testing. Calculate correct guesses divided by total guesses and the fraction of Bot rounds judged Human. Report counts alongside percentages. Review reasons for actual cues and discuss small sample size. Do not assume the bot fooled anyone.

### Data and privacy

One conversation runs at a time. Tabs with the same participant link share that conversation. The speaker names and chat messages stay in memory and clear after submission or reset. The host can observe the conversation live. Students should avoid posting identifiable details.

Completed votes append to **results.csv** beside app.py. Each row has a random session ID, participant code, actual partner, guess, correctness, seconds and optional reason. Close the CSV in Excel if saving fails. The live results.csv is ignored by Git. The archived study/blind-test.csv is a separate six-column export without session IDs. Check any free text for identifying details before preparing a separate results table and analysis for the report. The host dashboard shows only the current run.

## How it works

| File | Responsibility |
| --- | --- |
| eliza.py | Normalizes text, remembers facts, matches rules, reflects pronouns and recalls prior topics. |
| dialogue.json | Editable English patterns and response options. The first matching general rule wins. |
| room.py | Owns round assignment, timing, message bursts, typing delay and voting. |
| app.py | Serves the local interface and separates host and participant access. |
| web/ | Responsive interface, original SVG artwork and local DM Sans fonts with the included OFL license. |
| tests/test_conversation.py | Checks follow-up questions, memory and near misses. |
| tests/test_relay.py | Offline checks with a simulated clock and temporary results file. |

The engine checks personal facts first, then specific patterns, then topic replies. It favors unused response options and can bring an earlier topic back after two misses. Consecutive short messages are grouped so the bot can remember details and respond to the latest one. Its memory is temporary. It cannot reliably interpret sarcasm, complex reasoning, or an unexpected change of subject. No model, AI library, API key or internet connection is required for practice.

For automated checks, run `python -m unittest discover -s tests -v` using the Python command appropriate to your OS. To extend the dialogue, add an English pattern and replies in dialogue.json, restart, and test both a positive example and a near miss. A captured phrase can be inserted as {detail}.
