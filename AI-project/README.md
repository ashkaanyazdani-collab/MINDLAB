# MINDLAB · Artificial Intelligence

**Shiraz University** · Ashkan Yazdani, Hamidreza Refigh and Shahryar Ahmadi

## Phase One · What counts as intelligence?

Can a chatbot sound human while following a fixed set of rules? We explored this question by defining intelligence, testing that definition against eight cases and running a three-minute blind chat study.

- [Team definition and eight-case evaluation](phase%20one/Team-Definition.pdf)
- [Intelligence spectrum](phase%20one/MINDLAB-Intelligence-Spectrum.pdf)
- [Relay chatbot and instructions](phase%20one/Chatbot/README.md)
- [Blind-test results and analysis](phase%20one/Chatbot/study/README.md) · [Data](phase%20one/Chatbot/study/blind-test.csv)
- [AI usage log](phase%20one/Chatbot/AI_LOG.md)

### Individual arguments

| Team member | Topic |
| --- | --- |
| Ashkan Yazdani | [The Turing test](phase%20one/Individual%20Definitions/Ashkan-Yazdani-Turing-Test.pdf) |
| Hamidreza Refigh | [The Chinese room](phase%20one/Individual%20Definitions/Hamidreza-Refigh-Chinese-Room.pdf) |
| Shahryar Ahmadi | [Skill-acquisition efficiency](phase%20one/Individual%20Definitions/Shahryar-Ahmadi-Skill-Acquisition.pdf) |

### Run Relay locally

Use Python 3.11 or newer. From the directory containing this README, run

```bash
cd "phase one/Chatbot"
python3 app.py
```

On Windows, use `py app.py` or double-click `Start-Relay.bat`. The app uses the Python standard library. Run `python3 -m unittest discover -s tests -v` from the Chatbot directory to run the tests.

### Study result

Four of six participants identified their partner correctly. One of the three who spoke to Relay thought it was human. The sample is too small to estimate how often this would happen in a wider population.
