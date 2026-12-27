# MINDLAB

**Artificial Intelligence Course Project · Shiraz University**

![Python](https://img.shields.io/badge/Python-3.11+-3776AB?logo=python&logoColor=white)
![Status](https://img.shields.io/badge/Status-In_Progress-orange)
![Phase](https://img.shields.io/badge/Phase-1_of_4-00897B)

> What is intelligence, and can we build it?

MINDLAB is a four-phase project exploring some of the fundamental
questions behind artificial intelligence. It begins with defining
intelligence and gradually moves toward measuring it, building
computational models, and investigating modern AI research.

The project combines theoretical discussions, programming,
behavioral experiments, and interactive demonstrations.

## Project Roadmap

| Phase | Focus | Status |
|:-----:|-------|:------:|
| 01 | Defining Intelligence & The Turing Test | ✅ Completed |
| 02 | Measuring Intelligence & Abstract Reasoning | ⏳ Upcoming |
| 03 | Artificial Neurons & Neural Networks | ⏳ Upcoming |
| 04 | Frontiers of Artificial Intelligence | ⏳ Upcoming |

## Phase 01 — What Is Intelligence?

Can a machine appear intelligent without understanding what it says?

In the first phase, we examined different perspectives on intelligence,
developed our own working definition, and evaluated it against eight
cases ranging from a simple thermostat to a tool-making crow.

We also built Relay, a rule-based chatbot inspired by ELIZA, and
conducted a blind experiment to investigate how people distinguish
human conversation from machine-generated responses.

### Our Definition of Intelligence

> Intelligence is the ability to choose a strategy for reaching a goal
> and to learn or invent a new one. A new strategy adds a reusable
> method. Learning from few examples or applying the method in
> unfamiliar settings strengthens the evidence.

### Relay — An ELIZA-Inspired Chatbot

Relay uses pattern matching, contextual rules, and short-term
conversation memory to simulate natural English conversations.

#### Features

- Rule-based dialogue engine
- Regular expression pattern matching
- Short-term conversational memory
- Pronoun reflection
- Context-aware follow-up responses
- Simulated typing delays
- Responsive messaging interface
- Light and dark themes
- Blind-test mode with randomized partner assignments
- Automatic result collection and CSV export

The chatbot operates without language models, external AI services,
or third-party AI libraries.

### Blind Test Results

Six participants each completed a three-minute conversation with
either Relay or a hidden human teammate.

| Metric | Result |
|--------|-------:|
| Total participants | 6 |
| Human conversations | 3 |
| Chatbot conversations | 3 |
| Correct identifications | 4/6 |
| Overall identification accuracy | 66.7% |
| Chatbot mistaken for a human | 33.3% |
| Human mistaken for a chatbot | 33.3% |

Interestingly, one participant identified the chatbot as human,
while another identified a human as the chatbot.

Both participants referred to how natural the conversation felt,
suggesting that perceived naturalness can be an unreliable indicator
of who is behind a conversation.

The small sample size limits how broadly these findings can be
generalized.

### Deliverables

- [Individual Essays](AI-project/phase%20one/Individual%20Definitions/)
- [Team Definition & Eight-Case Evaluation](AI-project/phase%20one/Team-Definition.pdf)
- [Intelligence Spectrum](AI-project/phase%20one/MINDLAB-Intelligence-Spectrum.pdf)
- [Chatbot Source Code](AI-project/phase%20one/Chatbot/)
- [Experiment Results & Analysis](AI-project/phase%20one/Chatbot/study/)

## Getting Started

### Requirements

- Python 3.11 or newer
- A modern web browser

No additional Python packages are required for Phase One.

### Run the Chatbot

Open a terminal in the repository root.

```bash
cd "AI-project/phase one/Chatbot"
python app.py
```

### Run the Blind Test

```bash
python app.py --study
```

### Run the Tests

```bash
python -m unittest discover -s tests -v
```

For additional instructions, see the
[Chatbot Documentation](AI-project/phase%20one/Chatbot/README.md).

## Technologies

| Technology | Purpose |
|------------|---------|
| Python | Chatbot engine and local server |
| HTML5 | Interface structure |
| CSS3 | Responsive design and themes |
| JavaScript | Interactive messaging interface |
| JSON | Dialogue rules and response patterns |
| CSV | Experimental data collection |
| Git & GitHub | Version control and collaboration |

## Team Members

| Name | Field of Study |
|------|----------------|
| Ashkan Yazdani | Computer Science |
| Hamidreza Refigh | Computer Science |
| Shahryar Ahmadi | Computer Science |

## Academic Information

- **University:** Shiraz University
- **Course:** Artificial Intelligence
- **Project:** MINDLAB
- **Project Type:** Team Project

---

*This repository will be updated as subsequent phases are completed.*
