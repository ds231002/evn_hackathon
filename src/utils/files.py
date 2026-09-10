import json
from pathlib import Path

def file_exists(file_name: str) -> bool:
    return Path(file_name).is_file()

def modify_filename(
    file_path: str,
    name_suffix: str = "",
    file_suffix: str | None = None
) -> Path:
    path = Path(file_path)

    if file_suffix is None:
        file_suffix = path.suffix

    return path.with_name(path.stem + name_suffix + file_suffix)

def save_json(data: list[str], file_path: str):
    with open(file_path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

def load_json(file_name: str):
    with open(file_name, "r", encoding="utf-8") as f:
        return json.load(f)

def load_txt_line_by_line(file_path: str):
    with open(file_path, encoding="utf-8") as f:
        return [line.strip() for line in f if line.strip()]