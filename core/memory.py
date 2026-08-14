import json
import os


MEMORY_FILE = os.path.join(
    os.path.dirname(os.path.dirname(__file__)),
    "data",
    "memory.json"
)


def load_memory():
    if not os.path.exists(MEMORY_FILE):
        return {}

    try:
        with open(MEMORY_FILE, "r", encoding="utf-8") as file:
            return json.load(file)
    except (json.JSONDecodeError, OSError):
        return {}


def save_memory(memory):
    os.makedirs(os.path.dirname(MEMORY_FILE), exist_ok=True)

    with open(MEMORY_FILE, "w", encoding="utf-8") as file:
        json.dump(
            memory,
            file,
            ensure_ascii=False,
            indent=4
        )


def remember(category, key, value):
    memory = load_memory()

    if category not in memory:
        memory[category] = {}

    memory[category][key] = value

    save_memory(memory)


def forget(category, key):
    memory = load_memory()

    if category in memory and key in memory[category]:
        del memory[category][key]

        if not memory[category]:
            del memory[category]

        save_memory(memory)
        return True

    return False


def clear_memory():
    save_memory({})