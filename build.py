import argparse
import shutil
import subprocess
from datetime import date
from pathlib import Path
from urllib.parse import quote

from jinja2 import Environment, FileSystemLoader, StrictUndefined, select_autoescape
from markdown_it import MarkdownIt


ROOT = Path(__file__).resolve().parent
MARKDOWN = MarkdownIt("commonmark", {"html": False}).enable("table")


def creation_date(path):
    additions = subprocess.check_output(
        [
            "git", "log", "--follow", "--diff-filter=A", "--format=%as",
            "--", str(path.relative_to(ROOT)),
        ],
        cwd=ROOT,
        text=True,
    ).splitlines()
    # Use today's date when previewing a new note before its first commit.
    return additions[-1] if additions else date.today().isoformat()


def read_note(path):
    body = path.read_text(encoding="utf-8")
    environment = {}
    tokens = MARKDOWN.parse(body, environment)
    headings = [
        index for index, token in enumerate(tokens)
        if token.type == "heading_open" and token.tag == "h1"
    ]
    if headings != [0]:
        raise ValueError(f"{path.name}: start the article with its only level-one heading")

    _, heading_text, _, *body_tokens = tokens
    title = "".join(
        " " if part.type in {"softbreak", "hardbreak"} else part.content
        for part in heading_text.children
    ).strip()
    if not title:
        raise ValueError(f"{path.name}: the level-one heading must contain a title")

    filename = path.with_suffix(".html").name
    return {
        "date": creation_date(path),
        "title": title,
        "filename": filename,
        "url": f"notes/{quote(filename)}",
        "body_html": MARKDOWN.renderer.render(body_tokens, MARKDOWN.options, environment),
    }


def build(destination):
    templates = Environment(
        loader=FileSystemLoader(ROOT / "templates"),
        autoescape=select_autoescape(),
        undefined=StrictUndefined,
        trim_blocks=True,
        lstrip_blocks=True,
        keep_trailing_newline=True,
    )
    notes = [read_note(path) for path in sorted((ROOT / "notes").glob("*.md"))]
    notes.sort(key=lambda note: note["date"], reverse=True)
    (destination / "notes").mkdir(parents=True, exist_ok=True)
    shutil.copytree(ROOT / "assets", destination / "assets", dirs_exist_ok=True)
    note_images = ROOT / "notes" / "image"
    if note_images.is_dir():
        shutil.copytree(note_images, destination / "notes" / "image", dirs_exist_ok=True)

    index = templates.get_template("index.html")
    html = index.render(root=".", language="en", notes=notes)
    (destination / "index.html").write_text(html, encoding="utf-8")

    template = templates.get_template("note.html")
    for note in notes:
        html = template.render(root="..", language="zh-CN", note=note)
        (destination / "notes" / note["filename"]).write_text(html, encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Render LLVM Book Markdown notes")
    parser.add_argument("destination", nargs="?", type=Path, default=ROOT / "_site")
    build(parser.parse_args().destination)
