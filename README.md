# Resume Typst

A small resume renderer that combines private YAML data, a Jinja2 Typst template,
and Typst to produce `resume.typ` and `resume.pdf`.

The resume data and generated outputs are intentionally ignored by Git so this
project can be shared publicly without committing personal details.

## Requirements

- Python 3
- Typst

Check that Typst is available:

```sh
typst --version
```

## Setup

Create and activate a virtual environment:

```sh
python3 -m venv .venv
source .venv/bin/activate
```

Install the Python dependencies:

```sh
pip install -r requirements.txt
```

## Add Your Resume Data

Create a local YAML file with your resume data, for example:

```sh
cp path/to/your/resume.yaml resume.yaml
```

YAML files are ignored by Git, so your resume content stays local.

## Customize the Template

Start from the generic example template:

```sh
cp resume.example.typ.j2 resume.typ.j2
```

Edit `resume.typ.j2` to change the layout, sections, colors, fonts, or Typst
markup. Your local `resume.typ.j2` is ignored by Git, so you can make the resume
look however you want without publishing that design.

If `resume.typ.j2` does not exist, the renderer falls back to
`resume.example.typ.j2`.

## Render

By default, the renderer scans `.yaml` and `.yml` files in the project directory
and uses the first one with a top-level `name` field:

```sh
python render.py
```

To render a specific YAML file, pass it explicitly:

```sh
python render.py resume.yaml
```

The script writes:

- `resume.typ`
- `resume.pdf`

Both files are ignored by Git because they are generated from private resume
data.
