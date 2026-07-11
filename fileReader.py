import json
from pathlib import Path

def LoadFile(path):
    if path.exists():
        with open(path, "r", encoding="utf-8") as file:
            return json.load(file)
    return []


def SaveFile(text, path):
    with open(path, "w", encoding="utf-8") as file:
        json.dump(text, file, ensure_ascii=False, indent=2)


def ValidateMacro(data):
    """Return (is_valid, error_message) for this project's macro format."""
    if not isinstance(data, list):
        return False, "The top-level JSON value must be a list."

    for index, item in enumerate(data):
        position = f"Item {index + 1}"
        if not isinstance(item, dict):
            return False, f"{position} must be an object."
        if set(item) != {"type", "key"}:
            return False, f'{position} must contain exactly "type" and "key".'

        action_type = item["type"]
        key = item["key"]
        if action_type == "keyboard":
            if not isinstance(key, str) or not key:
                return False, f'{position}: a keyboard "key" must be a non-empty string.'
        elif action_type == "wait":
            if isinstance(key, bool) or not isinstance(key, (int, float)) or key < 0:
                return False, f'{position}: a wait "key" must be a non-negative number.'
        elif action_type == "mouse":
            valid, error = _validate_mouse(key)
            if not valid:
                return False, f"{position}: {error}"
        else:
            return False, f'{position}: unsupported type "{action_type}".'

    return True, ""


def _validate_mouse(key):
    if not isinstance(key, dict):
        return False, 'a mouse "key" must be an object.'
    is_click = set(key) == {"x", "y", "button", "count"}
    is_drag = set(key) == {"start", "end", "button", "count"}
    if not is_click and not is_drag:
        return False, 'a mouse key must describe a click with "x"/"y" or a drag with "start"/"end".'
    if key["button"] not in {"left", "middle", "right"}:
        return False, '"button" must be "left", "middle", or "right".'
    if isinstance(key["count"], bool) or not isinstance(key["count"], int) or key["count"] < 1:
        return False, '"count" must be a positive integer.'

    if is_click and _is_coordinate(key["x"]) and _is_coordinate(key["y"]):
        return True, ""
    if is_drag and _is_point(key["start"]) and _is_point(key["end"]):
        return True, ""
    if is_click:
        return False, '"x" and "y" must both be integers.'
    return False, '"start" and "end" must both be {"x": int, "y": int} objects.'


def _is_coordinate(value):
    return isinstance(value, int) and not isinstance(value, bool)


def _is_point(value):
    return (
        isinstance(value, dict)
        and set(value) == {"x", "y"}
        and _is_coordinate(value["x"])
        and _is_coordinate(value["y"])
    )


if __name__ == "__main__":
    macroPath = Path("macro.json")
    print(LoadFile(macroPath))
