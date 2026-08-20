import re
import json
from pathlib import Path
from openpyxl import load_workbook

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

def convert_xlsx_to_md(
    input_filepath: str | Path,
    output_filepath: str | Path | None = None,
    sheet_name: str | None = None,
    start_row: int = 2,
    category_col: int = 1,
    question_col: int = 2,
    answer_col: int = 3,
) -> Path:
    """Konvertiert eine Excel-Tabelle mit FAQ-Einträgen in eine Markdown-Datei."""

    input_filepath = Path(input_filepath)

    if output_filepath is None:
        output_filepath = input_filepath.with_suffix(".md")
    else:
        output_filepath = Path(output_filepath)

    wb = load_workbook(input_filepath, data_only=True)

    if sheet_name:
        ws = wb[sheet_name]
    else:
        ws = wb.worksheets[0]

    current_category = None

    with open(output_filepath, "w", encoding="utf-8") as f:

        for row in range(start_row, ws.max_row + 1):

            category = ws.cell(row, category_col).value
            question = ws.cell(row, question_col).value
            answer = ws.cell(row, answer_col).value

            category = "" if category is None else str(category).strip()
            question = "" if question is None else str(question).strip()
            answer = "" if answer is None else str(answer).strip()

            # Leere Zeilen überspringen
            if not category and not question and not answer:
                continue

            # Neue Kategorie
            if category and category != current_category:
                current_category = category
                f.write(f"\n## {category}\n\n")

            # Frage
            if question:
                f.write(f"### {question}\n")

            # Antwort
            if answer:
                f.write(f"{answer}\n\n")

    print(f"Markdown erfolgreich gespeichert: '{output_filepath}'.")

    return output_filepath

def convert_md_to_chunks(
    input_filepath: str | Path,
    output_filepath: str | Path | None = None,
    *,
    chunk_level: int = 3,
    ignore_first_level: bool = False
) -> list[str]:
    """
    Zerlegt eine Markdown-Datei in Chunks.
    Jeder Chunk beginnt bei einer Überschrift der gewünschten Ebene.
    Übergeordnete Überschriften werden als Kontext vorangestellt.
    Untergeordnete Inhalte bleiben Bestandteil des Chunks.

    Args:
        input_filepath: Pfad zur Markdown-Datei
        output_filepath: Optionaler Pfad für die JSON-Ausgabedatei
        chunk_level: Ebene der Überschriften, die als Chunk-Beginn dienen (1-6)
        ignore_first_level: Wenn True, wird die erste Ebene der Überschriften
                           (z.B. "# Hauptüberschrift") nicht in jedem Chunk enthalten sein
    """
    
    input_filepath = Path(input_filepath)

    if output_filepath is None:
        output_filepath = input_filepath.with_suffix(".json")
    else:
        output_filepath = Path(output_filepath)

    with open(input_filepath, "r", encoding="utf-8") as f:
        lines = f.readlines()

    heading_pattern = re.compile(r"^(#+)\s+(.*)$")

    chunks = []
    current_chunk = []

    # Speichert den aktuell gültigen Header jeder Ebene
    header_stack = {}

    collecting = False

    for line in lines:

        match = heading_pattern.match(line)

        if match:

            level = len(match.group(1))

            # Header aktualisieren
            header_stack[level] = line.rstrip()

            # tiefere Ebenen löschen
            header_stack = {
                k: v for k, v in header_stack.items()
                if k <= level
            }

            # Neuer Chunk beginnt
            if level == chunk_level:

                if current_chunk:
                    chunks.append("\n".join(current_chunk).strip())

                current_chunk = []

                # Kontext hinzufügen
                for l in range(1, chunk_level):
                    if l in header_stack:
                        # Wenn ignore_first_level=True und wir bei Ebene 1 sind, überspringen
                        if not (ignore_first_level and l == 1):
                            current_chunk.append(header_stack[l])

                # aktuelle Überschrift
                current_chunk.append(line.rstrip())

                collecting = True
                continue

            # Oberhalb der Chunk-Ebene
            if level < chunk_level:
                collecting = False

        if collecting:
            current_chunk.append(line.rstrip())

    if current_chunk:
        chunks.append("\n".join(current_chunk).strip())

    # Save to JSON file
    save_json(chunks, output_filepath)
    print(f"{len(chunks)} Chunks erfolgreich gespeichert: '{output_filepath}'.")

    return chunks