# 🌤️ AI Daily Life Assistant

A simple, modern daily dashboard built with **Python**, **Streamlit** and **SQLite**.
It keeps your tasks, notes and daily plan in one calm place — and the assistant
works fully **offline**, so no API key is needed.

## Features

| Page | What it does |
| --- | --- |
| 🏠 **Home** | Greeting, date, task/note stats, today's focus, schedule and latest note |
| 💬 **AI Chat** | Offline assistant that can add tasks, save notes, list tasks and plan your day |
| ✅ **Tasks** | Add tasks with priority, due date and time; filter, complete and delete |
| 🗓️ **Daily Planner** | Day-by-day timeline of timed tasks plus quick add and unscheduled tasks |
| 📝 **Notes** | Save notes with tags, search them and delete them |

## Project structure

```
ai-daily-life-assistant/
├── app.py                  # Streamlit UI, styling and the five pages
├── database.py             # SQLite tables and helper functions
├── ai_helper.py            # Tiny rule-based offline assistant
├── requirements.txt
├── README.md
├── .streamlit/
│   └── config.toml         # Theme colours
└── data/
    └── assistant.db        # Created automatically on first run
```

## Setup

> Requires Python 3.10 or newer.

**1. Create and activate a virtual environment:**

```powershell
python -m venv venv
venv\Scripts\activate
```

**2. Install the dependencies:**

```powershell
pip install -r requirements.txt
```

**3. Run the app:**

```powershell
streamlit run app.py
```

Then open <http://localhost:8501> in your browser.

## AI Chat commands

The assistant is rule-based and offline. Type one of these:

| You type | What happens |
| --- | --- |
| `add task Call the dentist` | Adds a task due today |
| `save note Buy milk and eggs` | Saves a note |
| `show my tasks` | Lists open tasks |
| `plan my day` | Suggests a simple plan for today |
| `what should I do` | Picks your next task |
| `help` | Shows all commands |

## Where is my data stored?

Everything lives in `data/assistant.db` next to the app. You can back it up by
copying that single file. Deleting it resets the app.

## Notes for beginners

- `database.py` is the only file that talks to SQLite.
- `ai_helper.py` is just a few `if` statements — no external AI service.
- `app.py` is intentionally a single file so the pages are easy to follow.
- All styling is plain CSS inside `app.py`.
