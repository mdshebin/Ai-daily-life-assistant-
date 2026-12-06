"""
ai_helper.py
------------
A tiny, offline "assistant" built with simple rules.
No API keys, no internet, no extra packages - it just understands
a few useful commands and replies with friendly text.
"""

import random
import re
from datetime import date, datetime, timedelta

import database

TIPS = [
    "Pick one task that matters most today and do it first.",
    "A short walk often fixes a stuck mind.",
    "Write things down so your head can stay quiet.",
    "Two minutes is enough to start. Momentum does the rest.",
    "Done is better than perfect.",
    "Leave a little empty space in your day on purpose.",
    "Drink some water. Seriously.",
    "If a task feels heavy, make it smaller.",
]

HELP_TEXT = """Here's what I can do:

- `add task Call the dentist` - save a task for today
- `save note Buy milk and eggs` - save a note
- `show my tasks` - list everything still open
- `plan my day` - suggest a simple order for today
- `what time is it` - current date and time

I'm a small offline helper, so I keep things simple. 🙂"""


def _clean_title(text):
    """Trim punctuation and capitalise the first letter."""
    title = text.strip(" .,:;-")
    return title[:1].upper() + title[1:] if title else ""


def _pretty_time(value):
    try:
        return datetime.strptime(value, "%H:%M").strftime("%I:%M %p").lstrip("0")
    except (TypeError, ValueError):
        return value


def _pretty_due(value):
    try:
        due = date.fromisoformat(value)
    except (TypeError, ValueError):
        return value or "no date"

    today = date.today()
    if due == today:
        return "today"
    if due == today + timedelta(days=1):
        return "tomorrow"
    return due.strftime("%d %b")


def get_reply(message):
    """Return the assistant's reply to a single message."""
    text = (message or "").strip()
    if not text:
        return "I'm here - type a message and I'll help."

    low = text.lower()

    # ---------------------------------------------------------- add a task
    for prefix in ("add a task", "add task", "new task", "remind me to", "todo:"):
        if low.startswith(prefix):
            title = _clean_title(text[len(prefix):])
            if not title:
                return ("Tell me what to add, for example:\n\n"
                        "`add task Call the dentist`")
            database.add_task(title, "Medium", date.today().isoformat())
            return (f"✅ Added **{title}** to today's tasks.\n\n"
                    "Open the **Tasks** page to give it a priority or time.")

    # ---------------------------------------------------------- add a note
    for prefix in ("add a note", "add note", "save note", "new note", "note:"):
        if low.startswith(prefix):
            content = text[len(prefix):].strip(" :")
            if not content:
                return ("Write your note after the command, for example:\n\n"
                        "`save note Buy milk and eggs`")
            title = content.splitlines()[0][:60]
            database.add_note(title, content, "Personal")
            return (f"📝 Saved your note: **{title}**\n\n"
                    "You'll find it on the **Notes** page.")

    # ---------------------------------------------------------- show tasks
    if ("task" in low or "todo" in low) and any(
        word in low for word in ("show", "list", "what", "my", "pending", "open", "due")
    ):
        tasks = database.get_tasks("pending")
        if not tasks:
            return "🎉 You have no open tasks. A rare and beautiful thing."

        lines = ["Here are your open tasks:"]
        for task in tasks[:6]:
            details = [task["priority"]]
            if task["due_date"]:
                details.append(_pretty_due(task["due_date"]))
            lines.append(f"- **{task['title']}** - {' · '.join(details)}")

        if len(tasks) > 6:
            lines.append(f"- ...and {len(tasks) - 6} more on the **Tasks** page.")
        return "\n".join(lines)

    # ---------------------------------------------------------- plan my day
    if "plan" in low or "schedule" in low:
        tasks = [
            task
            for task in database.get_tasks("pending")
            if task["due_date"] == date.today().isoformat()
        ]
        if not tasks:
            return ("Your day looks open. 🌿\n\n"
                    "Add one small task, then ask me to `plan my day` again.")

        suggested_times = ["09:00", "10:30", "12:00", "14:00", "15:30", "17:00"]
        entries = []
        for index, task in enumerate(tasks[:6]):
            when = task["due_time"] or suggested_times[min(index, len(suggested_times) - 1)]
            entries.append((when, task["title"]))
        entries.sort(key=lambda entry: entry[0])

        lines = ["Here's a simple plan for today:"]
        for when, title in entries:
            lines.append(f"- **{_pretty_time(when)}** - {title}")
        if len(tasks) > 6:
            lines.append(f"\nPlus {len(tasks) - 6} more on your Tasks page.")

        lines.append("\nStart with the first one. You don't have to do it all at once.")
        return "\n".join(lines)

    # ---------------------------------------------------------- what next
    if "what should i do" in low or "next task" in low:
        tasks = database.get_tasks("pending")
        if not tasks:
            return "Nothing is waiting for you. Add a task or take a real break. 🌿"
        top = tasks[0]
        return (f"Start with **{top['title']}** ({top['priority']} priority).\n\n"
                "Set a timer for 25 minutes and give it your full attention.")

    # ---------------------------------------------------------- greetings
    if re.search(r"\b(hi|hey|hello|yo)\b", low):
        hour = datetime.now().hour
        moment = "morning" if hour < 12 else "afternoon" if hour < 18 else "evening"
        return (f"Good {moment}! 🌤️\n\n"
                "I can add tasks, plan your day, or save notes. What do you need?")

    # ---------------------------------------------------------- date / time
    if any(part in low for part in ("what time", "current time", "what date", "today's date", "what day")):
        now = datetime.now()
        return (f"🕒 It's **{now.strftime('%I:%M %p').lstrip('0')}** on "
                f"**{now.strftime('%A, %d %B %Y')}**.")

    # ---------------------------------------------------------- thanks
    if any(word in low for word in ("thank", "thanks", "thx")):
        return "You're welcome! Small steps add up. 🙂"

    # ---------------------------------------------------------- help
    if "help" in low or "what can you do" in low:
        return HELP_TEXT

    # ---------------------------------------------------------- motivation
    if any(word in low for word in ("motivat", "quote", "inspire", "tired", "stressed")):
        return f"💪 {random.choice(TIPS)}"

    # ---------------------------------------------------------- fallback
    return ("I'm a simple offline assistant, so that one is beyond me. "
            "But here's what I'm good at:\n\n"
            "- `add task ...`\n"
            "- `save note ...`\n"
            "- `show my tasks`\n"
            "- `plan my day`\n\n"
            f"💡 {random.choice(TIPS)}")
