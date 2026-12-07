import json
import os

FILE = 'tasks.json'


def load_tasks():
    if not os.path.exists(FILE):
        return []
    try:
        with open(FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    except (json.JSONDecodeError, IOError):
        return []


def save_tasks(tasks):
    with open(FILE, 'w', encoding='utf-8') as f:
        json.dump(tasks, f, ensure_ascii=False, indent=2)


def next_id(tasks):
    if not tasks:
        return 1
    return max(t['id'] for t in tasks) + 1
