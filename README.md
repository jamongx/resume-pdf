# resume-pdf

Convert a Markdown resume (and optional cover letter) into polished, print-ready PDFs.

`resume-pdf` parses a single Markdown file into structured data, renders it through
[Jinja2](https://jinja.palletsprojects.com/) HTML templates, and prints the result to
PDF with a headless Chromium browser via [Playwright](https://playwright.dev/). Because it
renders through a real browser, the output matches modern CSS exactly — no fragile
PDF layout engine.

## Features

- **Markdown in, PDF out** — write your resume in plain Markdown, get a clean Letter-format PDF.
- **Resume + cover letter** — any text before the first `# ` heading is treated as a cover
  letter and rendered as a separate PDF.
- **Bilingual source** — only the English section is exported; content after a `# 한글 버전`
  heading is ignored, so you can keep both languages in one file.
- **Smart output naming** — the company name is derived from the input filename and used to
  build a dated output filename automatically.
- **Customizable templates** — HTML/CSS lives in `src/resume/templates/`.

## Requirements

- Python 3.12+
- [Poetry](https://python-poetry.org/)

## Installation

```bash
# Install dependencies
poetry install

# Install the Chromium browser used for rendering
poetry run playwright install chromium
```

## Configuration

Copy the example environment file and adjust it if needed:

```bash
cp .env.example .env
```

| Variable     | Default        | Description                               |
| ------------ | -------------- | ----------------------------------------- |
| `OUTPUT_DIR` | `~/Downloads`  | Directory where generated PDFs are saved. Supports `~`. |

## Usage

Using the convenience script:

```bash
./run.sh path/to/resume.md
```

Or directly via Poetry:

```bash
poetry run resume --input "path/to/resume.md"
```

### Options

| Flag                    | Description                                                            |
| ----------------------- | --------------------------------------------------------------------- |
| `--input`               | Input Markdown file (required).                                        |
| `--output-resume`       | Output resume PDF path (default: `$OUTPUT_DIR/YYYYMMDD_..._Resume_<Company>.pdf`). |
| `--output-cover-letter` | Output cover letter PDF path (default: `$OUTPUT_DIR/YYYYMMDD_..._CoverLetter_<Company>.pdf`). |

The company slug is derived from the input filename. For example:

```
Cover Letter & Resume - Patterson-UTI (Intermediate AI Developer).md  →  PattersonUTI
Cover Letter & Resume - LodgeLink.md                                  →  LodgeLink
20260416_JasonYang_Resume_PulseMedica.md                              →  PulseMedica
```

## Markdown format

The parser expects a specific structure. Everything before the first `# ` heading is the
optional cover letter; the resume section uses uppercase headers:

```markdown
Dear Hiring Manager,

... cover letter body ...

# Your Name

HIGHLIGHTS
- Highlight one
- Highlight two

TECHNICAL SKILLS
- Languages: Python, TypeScript, Go
- Cloud: AWS, GCP

WORK EXPERIENCE
Company Name
Job Title · 2022–Present
- Accomplishment one
- Accomplishment two

EDUCATION
- B.Sc. Computer Science, University Name

# 한글 버전
(this section and anything after it is ignored)
```

## Project structure

```
src/resume/
├── main.py                    # CLI entry point + Playwright PDF rendering
├── parser.py                  # Markdown → structured data
└── templates/
    ├── resume.html.j2         # Resume layout
    └── cover_letter.html.j2   # Cover letter layout
```

## License

MIT
