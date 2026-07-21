import json
import os
from datetime import datetime

HISTORY_FILE = "chat_history.json"

def load_history() -> list:
    """Load all saved sessions from JSON file."""
    if not os.path.exists(HISTORY_FILE):
        return []
    try:
        with open(HISTORY_FILE, "r") as f:
            return json.load(f)
    except Exception:
        return []

def save_session(repo_url: str, repo_name: str, messages: list):
    """Save current session to JSON file."""
    history = load_history()

    # Check if this repo already exists in history
    # If yes, update it instead of adding a duplicate
    for session in history:
        if session["repo_url"] == repo_url:
            session["messages"] = messages
            session["timestamp"] = datetime.now().strftime("%d %b %Y, %I:%M %p")
            session["message_count"] = len(messages)
            with open(HISTORY_FILE, "w") as f:
                json.dump(history, f, indent=2)
            return

    # New session — add to the top of the list
    new_session = {
        "repo_url": repo_url,
        "repo_name": repo_name,
        "timestamp": datetime.now().strftime("%d %b %Y, %I:%M %p"),
        "messages": messages,
        "message_count": len(messages)
    }

    history.insert(0, new_session)  # newest first

    # Keep only last 10 sessions
    history = history[:10]

    with open(HISTORY_FILE, "w") as f:
        json.dump(history, f, indent=2)

def delete_session(repo_url: str):
    """Delete a specific session by repo URL."""
    history = load_history()
    history = [s for s in history if s["repo_url"] != repo_url]
    with open(HISTORY_FILE, "w") as f:
        json.dump(history, f, indent=2)

def clear_all_history():
    """Delete all saved sessions."""
    if os.path.exists(HISTORY_FILE):
        os.remove(HISTORY_FILE)