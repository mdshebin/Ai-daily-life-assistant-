"""
AI Daily Life Assistant
-----------------------
A simple Streamlit dashboard with Home, AI Chat, Tasks, Daily Planner
and Notes. Data is stored in a local SQLite database.
"""

import html
from datetime import date, datetime, timedelta

import streamlit as st

import ai_helper
import database

# ----------------------------------------------------------------- page setup
st.set_page_config(
    page_title="AI Daily Life Assistant",
    page_icon="🌤️",
    layout="wide",
    initial_sidebar_state="expanded",
)

database.init_db()

TIME_OPTIONS = ["No time"] + [f"{hour:02d}:00" for hour in range(7, 23)]
PRIORITY_OPTIONS = ["High", "Medium", "Low"]

# ----------------------------------------------------------------- styling
st.markdown(
    """
    <style>
    :root {
        --ink: #191c2e;
        --muted: #8a90a6;
        --line: #e9ebf3;
        --indigo: #4f46e5;
    }

    html, body, [class*="css"] {
        font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
    }
    .block-container { padding-top: 2.2rem; padding-bottom: 4rem; max-width: 1160px; }
    #MainMenu, footer { visibility: hidden; }
    header[data-testid="stHeader"] { background: transparent; }
    [data-testid="stAppDeployButton"] { display: none; }

    /* ------------------------------------------------ sidebar */
    section[data-testid="stSidebar"] {
        background: #ffffff;
        border-right: 1px solid var(--line);
    }
    section[data-testid="stSidebar"] > div { padding-top: 1.4rem; }

    .brand { display: flex; align-items: center; gap: 12px; padding: 0 4px 18px; }
    .brand-logo {
        width: 44px; height: 44px; border-radius: 14px; flex: none;
        display: flex; align-items: center; justify-content: center;
        font-size: 22px; background: linear-gradient(135deg, #eef2ff, #f5e8ff);
        border: 1px solid #e6e9ff;
    }
    .brand-name { font-weight: 800; font-size: 1.02rem; letter-spacing: -0.02em; color: #1e1b4b; }
    .brand-sub { font-size: 0.7rem; color: var(--muted); letter-spacing: 0.07em; text-transform: uppercase; }

    section[data-testid="stSidebar"] .stButton button {
        justify-content: flex-start; width: 100%; text-align: left;
        background: transparent; color: #4b5563;
        border: 1px solid transparent; border-radius: 12px;
        padding: 0.55rem 0.85rem; font-weight: 500; box-shadow: none;
    }
    section[data-testid="stSidebar"] .stButton button > div { justify-content: flex-start; width: 100%; }
    section[data-testid="stSidebar"] .stButton button p { text-align: left; }
    section[data-testid="stSidebar"] .stButton button:hover {
        background: #f4f5fb; color: #4338ca; border-color: #eceef8;
    }
    section[data-testid="stSidebar"] .stButton button[kind="primary"] {
        background: #eef2ff; color: #4338ca; border-color: #e0e5ff; font-weight: 600;
    }
    .sidebar-footer {
        margin-top: 26px; padding-top: 16px; border-top: 1px solid #eef0f6;
        font-size: 0.72rem; color: #9aa1b5; line-height: 1.6;
    }

    /* ------------------------------------------------ headings */
    h1, h2, h3, h4 { color: var(--ink); letter-spacing: -0.02em; }
    .page-title { font-size: 1.75rem; font-weight: 800; letter-spacing: -0.03em; color: var(--ink); margin: 0 0 2px; }
    .page-sub { color: var(--muted); font-size: 0.92rem; margin-bottom: 18px; }

    /* ------------------------------------------------ hero */
    .hero {
        position: relative; overflow: hidden; border-radius: 24px;
        padding: 34px 38px; margin-bottom: 22px;
        background: linear-gradient(115deg, #4338ca 0%, #6d28d9 55%, #9333ea 100%);
        color: #fff; box-shadow: 0 20px 45px -22px rgba(76, 29, 149, 0.7);
    }
    .hero::after {
        content: ""; position: absolute; right: -60px; top: -80px;
        width: 260px; height: 260px; border-radius: 50%; background: rgba(255, 255, 255, 0.08);
    }
    .hero::before {
        content: ""; position: absolute; right: 90px; bottom: -120px;
        width: 200px; height: 200px; border-radius: 50%; background: rgba(255, 255, 255, 0.06);
    }
    .hero-badge {
        display: inline-block; font-size: 0.72rem; letter-spacing: 0.08em;
        text-transform: uppercase; background: rgba(255, 255, 255, 0.16);
        padding: 6px 12px; border-radius: 999px; margin-bottom: 14px; font-weight: 600;
    }
    .hero h1 { color: #fff; font-size: 2rem; font-weight: 800; margin: 0 0 8px; letter-spacing: -0.03em; }
    .hero p { color: rgba(255, 255, 255, 0.87); font-size: 0.98rem; margin: 0; max-width: 660px; }
    .hero p b { color: #fff; }

    /* ------------------------------------------------ cards */
    .stat-grid { display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 14px; }
    .stat-card {
        display: flex; align-items: center; gap: 12px; height: 100%; min-width: 0;
        background: #fff; border: 1px solid var(--line); border-radius: 18px;
        padding: 16px; box-shadow: 0 6px 24px rgba(23, 25, 60, 0.045);
    }
    .stat-card > div:last-child { min-width: 0; }
    .stat-icon {
        width: 40px; height: 40px; min-width: 40px; border-radius: 12px;
        display: flex; align-items: center; justify-content: center; font-size: 18px;
    }
    .stat-icon.indigo { background: #eef2ff; }
    .stat-icon.amber { background: #fff7e6; }
    .stat-icon.green { background: #e9f9f0; }
    .stat-icon.pink { background: #fdeef5; }
    .stat-value { font-size: 1.4rem; font-weight: 800; color: var(--ink); line-height: 1.1; }
    .stat-label { font-size: 0.75rem; color: var(--muted); margin-top: 2px; line-height: 1.25; }

    .home-grid { display: grid; grid-template-columns: 1.25fr 1fr; gap: 22px; align-items: start; }
    .planner-grid { display: grid; grid-template-columns: 1.65fr 1fr; gap: 22px; align-items: start; }

    .panel {
        background: #fff; border: 1px solid var(--line); border-radius: 20px;
        padding: 22px; box-shadow: 0 6px 24px rgba(23, 25, 60, 0.045);
    }
    .panel-head { display: flex; align-items: center; justify-content: space-between; margin-bottom: 14px; }
    .panel-title { font-weight: 700; font-size: 1rem; color: var(--ink); }
    .pill {
        font-size: 0.71rem; font-weight: 700; color: #4338ca;
        background: #eef2ff; padding: 4px 10px; border-radius: 999px;
    }

    .progress-track { height: 8px; background: #f0f1f7; border-radius: 999px; overflow: hidden; margin: 2px 0 14px; }
    .progress-fill { height: 100%; border-radius: 999px; background: linear-gradient(90deg, #6366f1, #a855f7); }

    .focus-item { display: flex; align-items: center; gap: 10px; padding: 10px 0; border-bottom: 1px solid #f1f2f8; }
    .focus-item:last-child { border-bottom: none; padding-bottom: 2px; }
    .dot { width: 9px; height: 9px; border-radius: 50%; flex: none; }
    .dot.high { background: #ef4444; }
    .dot.medium { background: #f59e0b; }
    .dot.low { background: #10b981; }
    .focus-title { flex: 1; font-size: 0.92rem; color: #2d3142; }
    .focus-title.done { text-decoration: line-through; color: #a6abbf; }

    .chip {
        font-size: 0.7rem; font-weight: 600; padding: 3px 9px;
        border-radius: 999px; background: #f3f4fa; color: #737a92; white-space: nowrap;
    }
    .chip.overdue { background: #fee2e2; color: #b91c1c; }
    .chip.high { background: #fee2e2; color: #b91c1c; }
    .chip.medium { background: #fef3c7; color: #b45309; }
    .chip.low { background: #d1fae5; color: #047857; }
    .chip.tag { background: #eef2ff; color: #4338ca; }

    .empty { text-align: center; padding: 18px 8px; color: #9aa1b5; font-size: 0.88rem; }
    .empty .emoji { font-size: 1.6rem; display: block; margin-bottom: 6px; }

    .task-row-title { font-weight: 600; font-size: 0.95rem; color: #22263a; padding-top: 2px; }
    .task-row-title.done { text-decoration: line-through; color: #a6abbf; }
    .task-meta { display: flex; gap: 6px; margin-top: 5px; flex-wrap: wrap; }

    .note-preview { font-size: 0.9rem; color: #4b5563; line-height: 1.55; }
    .note-preview-title { font-weight: 700; color: var(--ink); margin-bottom: 3px; }
    .note-preview-meta { font-size: 0.72rem; color: #9aa1b5; margin-top: 10px; }
    .note-title { font-size: 1.02rem; font-weight: 700; color: var(--ink); margin: 8px 0 4px; }

    .tip-panel { background: linear-gradient(135deg, #eef2ff, #faf5ff); border-color: #e0e5ff; }
    .tip-panel p { font-size: 0.88rem; color: #4c5170; line-height: 1.55; margin: 6px 0 0; }

    /* ------------------------------------------------ timeline */
    .timeline { display: flex; flex-direction: column; }
    .time-row { display: flex; gap: 14px; min-height: 34px; }
    .time-label { width: 52px; flex: none; font-size: 0.72rem; font-weight: 700; color: #9aa1b5; padding-top: 8px; text-align: right; }
    .time-body { flex: 1; border-left: 2px solid #eef0f8; padding: 4px 0 4px 16px; }
    .time-body.has-items { border-left-color: #c7d2fe; }
    .time-item {
        display: flex; align-items: center; gap: 8px;
        background: #f7f8ff; border: 1px solid #e6e9ff; border-radius: 10px;
        padding: 7px 12px; margin-bottom: 5px; font-size: 0.87rem; color: #2d3142;
    }
    .time-item.done { opacity: 0.55; }
    .time-item.done .time-item-title { text-decoration: line-through; }
    .time-item-title { flex: 1; }
    .time-mini { font-size: 0.72rem; color: #8a90a6; }

    /* ------------------------------------------------ chat */
    .chat-welcome {
        display: flex; gap: 16px; align-items: center;
        background: linear-gradient(120deg, #eef2ff, #faf5ff);
        border: 1px solid #e3e6ff; border-radius: 20px;
        padding: 20px 22px; margin-bottom: 16px;
    }
    .chat-welcome-emoji {
        width: 52px; height: 52px; min-width: 52px; border-radius: 16px;
        background: #fff; display: flex; align-items: center; justify-content: center;
        font-size: 26px; border: 1px solid #e6e9ff;
    }
    .chat-welcome-title { font-weight: 800; font-size: 1.05rem; color: var(--ink); }
    .chat-welcome-text { font-size: 0.9rem; color: #5b6178; line-height: 1.5; margin-top: 3px; }
    div[data-testid="stChatMessage"] {
        background: #fff; border: 1px solid var(--line); border-radius: 16px;
        padding: 12px 16px; box-shadow: 0 4px 18px rgba(23, 25, 60, 0.03);
    }

    div[data-testid="stVerticalBlockBorderWrapper"] {
        border-radius: 16px; border-color: var(--line) !important; background: #fff;
        box-shadow: 0 4px 18px rgba(23, 25, 60, 0.035);
    }
    div[data-testid="stForm"] {
        border-radius: 16px; border-color: var(--line); background: #fff;
    }

    @media (max-width: 1180px) {
        .stat-grid { grid-template-columns: repeat(2, minmax(0, 1fr)); }
        .home-grid, .planner-grid { grid-template-columns: 1fr; }
    }
    @media (max-width: 700px) {
        .hero { padding: 26px 24px; }
        .hero h1 { font-size: 1.6rem; }
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# ----------------------------------------------------------------- defaults
st.session_state.setdefault("page", "Home")
st.session_state.setdefault("messages", [])

NAV_ITEMS = [
    ("Home", "🏠   Home"),
    ("AI Chat", "💬   AI Chat"),
    ("Tasks", "✅   Tasks"),
    ("Daily Planner", "🗓️   Daily Planner"),
    ("Notes", "📝   Notes"),
]

TODAY = date.today()
TODAY_ISO = TODAY.isoformat()


# ----------------------------------------------------------------- helpers
def page_header(title, subtitle):
    st.markdown(
        f'<div class="page-title">{html.escape(title)}</div>'
        f'<div class="page-sub">{html.escape(subtitle)}</div>',
        unsafe_allow_html=True,
    )


def empty_state(emoji, text):
    return f'<div class="empty"><span class="emoji">{emoji}</span>{html.escape(text)}</div>'


def panel(title, body, pill=""):
    pill_html = f'<span class="pill">{html.escape(pill)}</span>' if pill else ""
    return (
        f'<div class="panel"><div class="panel-head">'
        f'<div class="panel-title">{html.escape(title)}</div>{pill_html}'
        f"</div>{body}</div>"
    )


def stat_card(icon, value, label, tone):
    return (
        f'<div class="stat-card"><div class="stat-icon {tone}">{icon}</div>'
        f'<div><div class="stat-value">{value}</div>'
        f'<div class="stat-label">{html.escape(label)}</div></div></div>'
    )


def pretty_date(value):
    """Turn '2026-12-06' into 'Today', 'Tomorrow' or '06 Dec'."""
    if not value:
        return ""
    try:
        day = date.fromisoformat(value)
    except ValueError:
        return value

    if day == TODAY:
        return "Today"
    if day == TODAY + timedelta(days=1):
        return "Tomorrow"
    return day.strftime("%d %b")


def pretty_time(value):
    """Turn '14:00' into '2:00 PM'."""
    if not value:
        return ""
    try:
        return datetime.strptime(value, "%H:%M").strftime("%I:%M %p").lstrip("0")
    except ValueError:
        return value


def due_info(task):
    """Return (label, css_class) for a task's due date."""
    due = task["due_date"]
    if not due:
        return None
    if due < TODAY_ISO and not task["done"]:
        return f"Overdue · {pretty_date(due)}", "overdue"
    return pretty_date(due), ""


# ================================================================= HOME
def render_home():
    tasks = database.get_tasks("all")
    notes = database.get_notes()
    pending = [task for task in tasks if not task["done"]]
    completed = [task for task in tasks if task["done"]]
    today_tasks = [task for task in tasks if task["due_date"] == TODAY_ISO]
    done_today = [task for task in today_tasks if task["done"]]

    hour = datetime.now().hour
    greeting = "Good morning" if hour < 12 else "Good afternoon" if hour < 18 else "Good evening"

    open_count = len(pending)
    note_count = len(notes)
    summary = (
        f"You have <b>{open_count}</b> open task{'s' if open_count != 1 else ''} "
        f"and <b>{note_count}</b> saved note{'s' if note_count != 1 else ''}. "
        "Small steps, one at a time."
        if open_count or note_count
        else "Your board is clear. Add a task or capture a thought when you're ready."
    )

    st.markdown(
        f"""
        <div class="hero">
            <div class="hero-badge">{TODAY.strftime('%A, %d %B %Y')}</div>
            <h1>{greeting} 👋</h1>
            <p>{summary}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    due_today = [task for task in pending if task["due_date"] == TODAY_ISO]
    cards = [
        ("📌", open_count, "Open tasks", "indigo"),
        ("⏰", len(due_today), "Due today", "amber"),
        ("✅", len(completed), "Completed", "green"),
        ("📝", note_count, "Notes saved", "pink"),
    ]
    cards_html = "".join(
        stat_card(icon, value, label, tone) for icon, value, label, tone in cards
    )
    st.markdown(f'<div class="stat-grid">{cards_html}</div>', unsafe_allow_html=True)

    st.write("")

    # ---------------------------------------------------------- today's focus
    focus = [task for task in pending if task["due_date"] and task["due_date"] <= TODAY_ISO]
    rows = ""
    for task in focus[:6]:
        label, css = due_info(task) or ("", "")
        chip = f'<span class="chip {css}">{html.escape(label)}</span>' if label else ""
        rows += (
            f'<div class="focus-item"><span class="dot {task["priority"].lower()}"></span>'
            f'<span class="focus-title">{html.escape(task["title"])}</span>{chip}</div>'
        )
    if not focus:
        rows = empty_state("🌿", "Nothing due today. Enjoy the breathing room.")

    percent = round(len(done_today) / len(today_tasks) * 100) if today_tasks else 0
    progress = (
        f'<div class="progress-track"><div class="progress-fill" style="width:{percent}%"></div></div>'
    )
    focus_pill = f"{len(done_today)}/{len(today_tasks)} done" if today_tasks else "Nothing due"

    # ---------------------------------------------------------- schedule
    scheduled = sorted(
        [task for task in today_tasks if task["due_time"]],
        key=lambda task: task["due_time"],
    )
    schedule_rows = ""
    for task in scheduled[:5]:
        rows_class = "done" if task["done"] else ""
        schedule_rows += (
            f'<div class="focus-item"><span class="dot {task["priority"].lower()}"></span>'
            f'<span class="focus-title {rows_class}">{html.escape(task["title"])}</span>'
            f'<span class="chip">{pretty_time(task["due_time"])}</span></div>'
        )
    if not scheduled:
        schedule_rows = empty_state("🗓️", "No timed tasks today.")

    # ---------------------------------------------------------- latest note
    if notes:
        latest = notes[0]
        preview = latest["content"].strip().replace("\n", " ")
        if len(preview) > 150:
            preview = preview[:147] + "..."
        note_body = (
            f'<div class="note-preview"><div class="note-preview-title">'
            f'{html.escape(latest["title"])}</div>'
            f'<div>{html.escape(preview)}</div>'
            f'<div class="note-preview-meta">{html.escape(latest["tag"])} · '
            f'{pretty_date(latest["created_at"][:10])}</div></div>'
        )
    else:
        note_body = empty_state("💭", "Your first note will appear here.")

    focus_html = panel("Today's focus", progress + rows, focus_pill)
    if len(pending) > len(focus):
        focus_html += (
            f'<div class="page-sub" style="margin:10px 0 0">'
            f'{len(pending) - len(focus)} more open tasks - the rest are on the Tasks page.'
            f"</div>"
        )

    right_html = panel("Today's schedule", schedule_rows) + (
        f'<div style="margin-top:16px">{panel("Latest note", note_body)}</div>'
    )

    st.markdown(
        f'<div class="home-grid"><div>{focus_html}</div><div>{right_html}</div></div>',
        unsafe_allow_html=True,
    )


# ================================================================= AI CHAT
def send_message(prompt):
    """Save the message, get a reply and show both right away."""
    st.session_state.messages.append({"role": "user", "content": prompt})
    reply = ai_helper.get_reply(prompt)
    st.session_state.messages.append({"role": "assistant", "content": reply})

    with st.chat_message("user", avatar="🙂"):
        st.markdown(prompt)
    with st.chat_message("assistant", avatar="🤖"):
        st.markdown(reply)


def render_chat():
    header_col, button_col = st.columns([3, 1])
    with header_col:
        page_header("AI Chat", "Your friendly offline assistant - no API key needed.")
    with button_col:
        st.write("")
        if st.button("Clear chat", use_container_width=True):
            st.session_state.messages = []
            st.rerun()

    if not st.session_state.messages:
        st.markdown(
            """
            <div class="chat-welcome">
                <div class="chat-welcome-emoji">🤖</div>
                <div>
                    <div class="chat-welcome-title">Hi, I'm your daily assistant</div>
                    <div class="chat-welcome-text">
                        Ask me to add a task, plan your day, or save a note.
                        I run fully offline, so I keep things simple.
                    </div>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    for message in st.session_state.messages:
        avatar = "🤖" if message["role"] == "assistant" else "🙂"
        with st.chat_message(message["role"], avatar=avatar):
            st.markdown(message["content"])

    clicked = None
    if not st.session_state.messages:
        first, second, third = st.columns(3)
        if first.button("🗓️  Plan my day", use_container_width=True):
            clicked = "plan my day"
        if second.button("✅  Show my tasks", use_container_width=True):
            clicked = "show my tasks"
        if third.button("📝  Save a note", use_container_width=True):
            clicked = "save note Remember to water the plants"

    if clicked:
        send_message(clicked)

    prompt = st.chat_input("Ask me to add a task, plan your day, or save a note...")
    if prompt:
        send_message(prompt)


# ================================================================= TASKS
def render_tasks():
    page_header("Tasks", "Capture what matters, then tick it off.")

    st.markdown("#### ➕ New task")
    with st.form("add_task_form", clear_on_submit=True):
        title = st.text_input("Task", placeholder="e.g. Call the dentist")
        priority_col, due_col = st.columns(2)
        priority = priority_col.selectbox("Priority", PRIORITY_OPTIONS, index=1)
        due = due_col.date_input("Due date", value=TODAY)
        time_choice = st.selectbox("Time", TIME_OPTIONS)

        submitted = st.form_submit_button("Add task", type="primary", use_container_width=True)

    if submitted:
        if not title.strip():
            st.warning("Please write a task title first.")
        else:
            due_time = "" if time_choice == "No time" else time_choice
            database.add_task(title, priority, due.isoformat(), due_time)
            st.toast("Task added ✅")

    filter_col, info_col = st.columns([2.4, 1])
    with filter_col:
        choice = st.radio(
            "Filter tasks",
            ["All", "Pending", "Completed"],
            horizontal=True,
            label_visibility="collapsed",
        )
    status = {"All": "all", "Pending": "pending", "Completed": "completed"}[choice]
    tasks = database.get_tasks(status)

    with info_col:
        st.markdown(
            f'<div class="page-sub" style="text-align:right;padding-top:8px;margin:0">'
            f"{len(tasks)} task{'s' if len(tasks) != 1 else ''}</div>",
            unsafe_allow_html=True,
        )

    if not tasks:
        st.markdown(
            empty_state(
                "🍃",
                "No tasks here yet. Add one above and it will show up right away.",
            ),
            unsafe_allow_html=True,
        )
        return

    for task in tasks:
        with st.container(border=True):
            check_col, text_col, delete_col = st.columns([0.09, 0.78, 0.13])

            with check_col:
                checked = st.checkbox(
                    "Done",
                    value=bool(task["done"]),
                    key=f"toggle_{task['id']}",
                    label_visibility="collapsed",
                )

            with text_col:
                title_class = "done" if task["done"] else ""
                chips = f'<span class="chip {task["priority"].lower()}">{task["priority"]}</span>'
                info = due_info(task)
                if info:
                    chips += f'<span class="chip {info[1]}">{html.escape(info[0])}</span>'
                if task["due_time"]:
                    chips += f'<span class="chip">{pretty_time(task["due_time"])}</span>'

                st.markdown(
                    f'<div class="task-row-title {title_class}">{html.escape(task["title"])}</div>'
                    f'<div class="task-meta">{chips}</div>',
                    unsafe_allow_html=True,
                )

            with delete_col:
                if st.button(
                    "🗑",
                    key=f"delete_task_{task['id']}",
                    help="Delete task",
                    use_container_width=True,
                ):
                    database.delete_task(task["id"])
                    st.rerun()

            if checked != bool(task["done"]):
                database.toggle_task(task["id"])
                st.rerun()


# ================================================================= PLANNER
def render_planner():
    page_header("Daily Planner", "Give your day a gentle shape, block by block.")

    selected = st.date_input("Choose a day", value=TODAY, key="planner_date")
    selected_iso = selected.isoformat()

    st.markdown("#### ➕ Add to this day")
    with st.form("planner_add_form", clear_on_submit=True):
        title = st.text_input("Task", placeholder="e.g. Deep work block")
        time_col, priority_col = st.columns(2)
        time_choice = time_col.selectbox("Time", TIME_OPTIONS)
        priority = priority_col.selectbox("Priority", PRIORITY_OPTIONS, index=1)
        submitted = st.form_submit_button("Add task", type="primary", use_container_width=True)

    if submitted:
        if not title.strip():
            st.warning("Please write a task title first.")
        else:
            due_time = "" if time_choice == "No time" else time_choice
            database.add_task(title, priority, selected_iso, due_time)
            st.toast("Added to your day ✅")

    tasks = database.get_tasks(due_date=selected_iso)
    scheduled = sorted(
        [task for task in tasks if task["due_time"]],
        key=lambda task: task["due_time"],
    )
    unscheduled = [task for task in tasks if not task["due_time"]]

    unscheduled_rows = ""
    for task in unscheduled:
        done_class = "done" if task["done"] else ""
        unscheduled_rows += (
            f'<div class="focus-item"><span class="dot {task["priority"].lower()}"></span>'
            f'<span class="focus-title {done_class}">{html.escape(task["title"])}</span>'
            f'<span class="chip">{task["priority"]}</span></div>'
        )
    if not unscheduled:
        unscheduled_rows = empty_state("🕊️", "Nothing floating around - every task has a time.")

    right_html = panel(
        "Anytime",
        unscheduled_rows,
        str(len(unscheduled)) if unscheduled else "",
    )
    right_html += (
        '<div style="margin-top:16px">'
        '<div class="panel tip-panel"><div class="panel-title">💡 Planner tip</div>'
        "<p>Put your most important task in your first free block. "
        "Everything else can wait its turn.</p></div></div>"
    )

    done_count = len([task for task in tasks if task["done"]])
    pill = f"{done_count}/{len(tasks)} done" if tasks else ""

    if not scheduled:
        body = empty_state(
            "🗓️",
            "No timed tasks for this day yet. Add one above, or give an existing task a time on the Tasks page.",
        )
    else:
        hours = [int(task["due_time"][:2]) for task in scheduled]
        start = min([8] + hours)
        end = max([20] + hours)

        timeline = '<div class="timeline">'
        for hour in range(start, end + 1):
            hour_tasks = [
                task for task in scheduled if int(task["due_time"][:2]) == hour
            ]
            body_class = "has-items" if hour_tasks else ""
            items = ""
            for task in hour_tasks:
                done_class = "done" if task["done"] else ""
                tick = " · done" if task["done"] else ""
                items += (
                    f'<div class="time-item {done_class}">'
                    f'<span class="dot {task["priority"].lower()}"></span>'
                    f'<span class="time-item-title">{html.escape(task["title"])}</span>'
                    f'<span class="time-mini">{pretty_time(task["due_time"])}{tick}</span>'
                    f"</div>"
                )
            timeline += (
                f'<div class="time-row"><div class="time-label">{hour:02d}:00</div>'
                f'<div class="time-body {body_class}">{items}</div></div>'
            )
        timeline += "</div>"
        body = timeline

    timeline_panel = panel(f"Timeline · {selected.strftime('%A, %d %b')}", body, pill)
    st.markdown(
        f'<div class="planner-grid"><div>{timeline_panel}</div><div>{right_html}</div></div>',
        unsafe_allow_html=True,
    )


# ================================================================= NOTES
def note_card(note):
    with st.container(border=True):
        st.markdown(
            f'<span class="chip tag">{html.escape(note["tag"])}</span>'
            f'<div class="note-title">{html.escape(note["title"])}</div>',
            unsafe_allow_html=True,
        )
        st.markdown(note["content"])
        st.caption(f"Saved {pretty_date(note['created_at'][:10])}")
        if st.button("Delete note", key=f"delete_note_{note['id']}", use_container_width=True):
            database.delete_note(note["id"])
            st.rerun()


def render_notes():
    page_header("Notes", "A quiet place for thoughts, lists and little ideas.")

    st.markdown("#### ➕ New note")
    with st.form("add_note_form", clear_on_submit=True):
        title_col, tag_col = st.columns([2, 1])
        title = title_col.text_input("Title", placeholder="e.g. Weekend ideas")
        tag = tag_col.selectbox("Tag", database.NOTE_TAGS)
        content = st.text_area(
            "Note",
            height=130,
            placeholder="Write anything... you can use line breaks and simple markdown.",
        )
        submitted = st.form_submit_button("Save note", type="primary", use_container_width=True)

    if submitted:
        if not content.strip():
            st.warning("Write something first - even one line counts.")
        else:
            note_title = title.strip() or content.strip().splitlines()[0][:60]
            database.add_note(note_title, content, tag)
            st.toast("Note saved 📝")

    search = st.text_input(
        "Search notes",
        placeholder="🔍  Search by title, content or tag...",
        label_visibility="collapsed",
    )
    notes = database.get_notes(search)

    st.markdown(
        f'<div class="page-sub" style="margin-top:8px">'
        f"{len(notes)} note{'s' if len(notes) != 1 else ''}"
        f"{' matching your search' if search.strip() else ''}</div>",
        unsafe_allow_html=True,
    )

    if not notes:
        st.markdown(
            empty_state("💭", "No notes yet. Capture your first thought above."),
            unsafe_allow_html=True,
        )
        return

    left, right = st.columns(2, gap="medium")
    for index, note in enumerate(notes):
        with left if index % 2 == 0 else right:
            note_card(note)


# ================================================================= sidebar
with st.sidebar:
    st.markdown(
        """
        <div class="brand">
            <div class="brand-logo">🌤️</div>
            <div>
                <div class="brand-name">Daily Assistant</div>
                <div class="brand-sub">Plan · Focus · Reflect</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    for page_name, label in NAV_ITEMS:
        active = st.session_state.page == page_name
        if st.button(
            label,
            key=f"nav_{page_name}",
            use_container_width=True,
            type="primary" if active else "secondary",
        ):
            st.session_state.page = page_name
            st.rerun()

    st.markdown(
        '<div class="sidebar-footer">Offline AI · SQLite storage<br>'
        "Your data stays on this computer.</div>",
        unsafe_allow_html=True,
    )


# ================================================================= run page
PAGES = {
    "Home": render_home,
    "AI Chat": render_chat,
    "Tasks": render_tasks,
    "Daily Planner": render_planner,
    "Notes": render_notes,
}

PAGES[st.session_state.page]()
