#!/usr/bin/env python3
"""Render a local resume YAML file -> resume.typ -> resume.pdf via Jinja2 + Typst."""

import re
import subprocess
import sys
from datetime import datetime
from pathlib import Path

import yaml
from jinja2 import Environment, FileSystemLoader

HERE = Path(__file__).parent
LOCAL_TEMPLATE_FILE = "resume.typ.j2"
EXAMPLE_TEMPLATE_FILE = "resume.example.typ.j2"
EXAMPLE_YAML_FILE = "resume.example.yaml"
OUTPUT_TYP = HERE / "resume.typ"
OUTPUT_PDF = HERE / "resume.pdf"


def find_yaml_file() -> Path:
    if len(sys.argv) > 1:
        return Path(sys.argv[1])

    example_yaml = HERE / EXAMPLE_YAML_FILE
    candidates = [
        candidate
        for candidate in sorted(HERE.glob("*.yaml")) + sorted(HERE.glob("*.yml"))
        if candidate != example_yaml
    ]
    for candidate in candidates:
        try:
            with candidate.open() as f:
                data = yaml.safe_load(f)
        except yaml.YAMLError:
            continue
        if isinstance(data, dict) and data.get("name"):
            return candidate

    if example_yaml.exists():
        return example_yaml

    if not candidates:
        print("No resume YAML file found. Add one or pass it explicitly, for example:")
        print("  python render.py path/to/resume.yaml")
        sys.exit(1)

    print("No YAML file with a top-level 'name' field was found.")
    print("Pass the resume file explicitly, for example:")
    for candidate in candidates:
        print(f"  python render.py {candidate}")
    sys.exit(1)


def find_template_file() -> str:
    if (HERE / LOCAL_TEMPLATE_FILE).exists():
        return LOCAL_TEMPLATE_FILE
    return EXAMPLE_TEMPLATE_FILE


# ── Jinja2 filters ────────────────────────────────────────────────────────────

def format_date(value: str) -> str:
    """Format YYYY-MM or YYYY-MM-DD to 'Mon YYYY'. Pass 'present' through."""
    if not value or value == "present":
        return str(value)
    try:
        for fmt in ("%Y-%m-%d", "%Y-%m"):
            try:
                return datetime.strptime(str(value), fmt).strftime("%b %Y")
            except ValueError:
                continue
    except Exception:
        pass
    return str(value)


_MD_BOLD = re.compile(r'\*\*(.+?)\*\*')
# single asterisks not adjacent to another asterisk, so ** bold markers are left alone
_MD_ITALIC = re.compile(r'(?<!\*)\*(?!\*)(.+?)(?<!\*)\*(?!\*)')
_MD_LINK = re.compile(r'\[([^\]]+)\]\(([^)]+)\)')


def md_inline(text: str) -> str:
    """Convert minimal inline Markdown (bold, italic, links) to Typst."""
    if not text:
        return ""
    text = str(text)
    text = _MD_LINK.sub(lambda m: f'#link("{m.group(2)}")[{m.group(1)}]', text)
    # italic before bold: bold becomes Typst *...*, which the italic pass must not re-match
    text = _MD_ITALIC.sub(lambda m: f'_{m.group(1)}_', text)
    text = _MD_BOLD.sub(lambda m: f'*{m.group(1)}*', text)
    return text


# ── Main ──────────────────────────────────────────────────────────────────────

def main() -> None:
    yaml_file = find_yaml_file()

    with yaml_file.open() as f:
        data = yaml.safe_load(f)

    env = Environment(
        loader=FileSystemLoader(str(HERE)),
        trim_blocks=True,
        lstrip_blocks=True,
        keep_trailing_newline=True,
    )
    env.filters["format_date"] = format_date
    env.filters["md_inline"] = md_inline

    template = env.get_template(find_template_file())
    rendered = template.render(**data)

    OUTPUT_TYP.write_text(rendered, encoding="utf-8")
    print(f"Written: {OUTPUT_TYP}")

    try:
        result = subprocess.run(
            ["typst", "compile", str(OUTPUT_TYP), str(OUTPUT_PDF)],
            capture_output=True,
            text=True,
        )
        if result.returncode == 0:
            print(f"PDF generated: {OUTPUT_PDF}")
        else:
            print("typst error:", result.stderr, file=sys.stderr)
            sys.exit(1)
    except FileNotFoundError:
        print("typst not found – .typ file written, compile manually with:")
        print(f"  typst compile {OUTPUT_TYP} {OUTPUT_PDF}")


if __name__ == "__main__":
    main()
