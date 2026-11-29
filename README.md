# AI Career Path Planner and Skill Gap Analyzer

> **Student group project** (CSC649, Universiti Teknologi MARA). Not a commercial product. Interview scoring is a simple rule-based demo, not a real assessment of ability.

A desktop app that helps IT students find out where their skills fall short for a target career. The user picks a career track, rates their skills, answers a short mock interview, and gets a skill-gap report and an AI-generated learning roadmap.

## Features

- **Skill Audit:** choose one of 9 career tracks (e.g. Web Developer, Data Scientist, AI Engineer) and rate the skills for that track from 1 to 5.
- **Mock Interview:** field-specific questions at easy, medium or hard level, adapting to the user's rating and previous answers. Answers get rule-based scores.
- **Skill Gap Report:** combines self-rating and interview score into an overall readiness score, a readiness level and the top skill gaps.
- **AI Learning Roadmap:** sends the gap report to Gemini 2.5 Flash (with Google Search grounding) to generate a short roadmap with learning links.

## Screenshots

*(Add images to the `screenshots/` folder, then link them like this.)*

<!-- ![Skill assessment](screenshots/skill_assessment.png) -->

## Tech stack

- Python 3.10+
- CustomTkinter and Pillow (desktop interface)
- Google Gen AI SDK (`google-genai`) with Gemini 2.5 Flash
- python-dotenv (reads the API key from a local file)

## Project structure

| File | Purpose |
|---|---|
| `main.py` | App window and UI (tabs, sliders, chat panel, report window) |
| `career_service.py` | Skill list for each career track |
| `interview_manager.py` | Question bank, adaptive difficulty, answer scoring |
| `skill_gap.py` | Skill gap and readiness score calculation |
| `gemini_service.py` | Gemini API call for the roadmap |

## Run it

1. Install Python 3.10 or newer.
2. Install the packages:
   ```
   pip install -r requirements.txt
   ```
   In PyCharm: open the project, then click the "Install requirements" prompt, or use the terminal tab.
3. Get a free API key from [Google AI Studio](https://aistudio.google.com/apikey).
4. Copy `.env.example` to a new file named `.env` and put your own key in it:
   ```
   GEMINI_API_KEY=your_key_here
   ```
   The `.env` file is ignored by Git, so your key is never uploaded.
5. Run `main.py`.

Without a key the app still works, except the roadmap tab, which shows a message asking for the key.

## My contribution

- Came up with the project idea and the features
- Designed the user interface
- Drew the system flowchart
- Wrote the introduction of the project report

The scoring logic, interview engine and Gemini integration were built by my teammates.

## Limitations

- Interview answers are scored by simple rules (answer length and keywords), not by AI.
- Only some career tracks have hand-written questions; the others use generic question templates.
- The roadmap needs an internet connection and a valid API key.
