from __future__ import annotations
from dataclasses import dataclass
from pathlib import Path

@dataclass(frozen=True)
class Note:
    note_id: str
    path: Path
    title: str
    text: str

def load_notes(notes_dir: Path, exts: tuple[str, ...] = (".md", ".txt")) -> list[Note]:
    if not notes_dir.exists() or not notes_dir.is_dir():
        raise FileNotFoundError(f"Notes directory not found: {notes_dir}")

    paths = sorted([p for p in notes_dir.rglob("*") if p.suffix.lower() in exts and p.is_file()])
    notes: list[Note] = []

    for p in paths:
        raw = p.read_text(encoding="utf-8", errors="ignore").strip()
        if not raw:
            continue
        title = p.stem.replace("_", " ").strip()
        note_id = str(p.relative_to(notes_dir)).replace("\\", "/")
        notes.append(Note(note_id=note_id, path=p, title=title, text=raw))

    if not notes:
        raise ValueError(f"No notes found in {notes_dir} with extensions {exts}")

    return notes