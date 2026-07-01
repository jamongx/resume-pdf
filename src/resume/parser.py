"""Parse the LodgeLink resume markdown into structured data."""
import re
from pathlib import Path


def parse_resume(md_path: Path) -> dict:
    text = md_path.read_text()

    # Extract cover letter (before the first "# " heading)
    cover_match = re.search(r"^(.*?)(?=^# )", text, re.DOTALL | re.MULTILINE)
    cover_raw = cover_match.group(1).strip() if cover_match else ""
    cover_html = _parse_cover_letter(cover_raw) if cover_raw else ""

    # Extract only the English resume section (between first "# " heading and "# 한글 버전", or end of file)
    match = re.search(r"^# .+?(?=^# 한글 버전)", text, re.DOTALL | re.MULTILINE)
    if not match:
        match = re.search(r"^# .+", text, re.DOTALL | re.MULTILINE)
    if not match:
        raise ValueError("Could not find resume section in markdown")
    resume_text = match.group(0)

    return {
        "highlights": _parse_section(resume_text, "HIGHLIGHTS"),
        "skills": _parse_skills(resume_text),
        "jobs": _parse_jobs(resume_text),
        "education": _parse_section(resume_text, "EDUCATION"),
        "cover_letter_html": cover_html,
    }


def _parse_cover_letter(text: str) -> str:
    """Convert cover letter markdown to HTML."""
    text = text.strip()
    # Remove trailing --- at end of text
    text = re.sub(r"\s*---+\s*$", "", text)
    # Collapse multiple blank lines into one
    text = re.sub(r"\n{3,}", "\n\n", text)
    # Remove --- separators entirely
    text = re.sub(r"\n---+\n", "\n\n", text)

    lines = text.split("\n")
    html_lines = []
    prev_blank = False

    for line in lines:
        line = line.rstrip()
        if line == "":
            if not prev_blank:
                html_lines.append('<div class="cl-spacer"></div>')
            prev_blank = True
            continue
        prev_blank = False

        if line.startswith("**") and line.endswith("**") and len(line) > 4:
            content = line[2:-2]
            # Inline bold inside section titles
            content = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", content)
            html_lines.append(f'<p class="cl-section-title">{content}</p>')
        else:
            line = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", line)
            line = re.sub(r"\*([^*]+)\*", r"<em>\1</em>", line)
            html_lines.append(f"<p>{line}</p>")

    return "\n".join(html_lines)


def _clean(text: str) -> str:
    """Remove markdown artifacts and clean up text."""
    text = re.sub(r"\s*---+\s*", " ", text)  # remove horizontal rules
    text = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", text)  # **bold**
    text = re.sub(r"\*([^*]+)\*", r"<em>\1</em>", text)  # *italic*
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def _parse_section(text: str, section_name: str) -> list[str]:
    """Extract bullet points from a named section."""
    pattern = rf"{section_name}\s*\n(.*?)(?=\n[A-Z\s]{{4,}}\n|\Z)"
    match = re.search(pattern, text, re.DOTALL)
    if not match:
        return []
    block = match.group(1)
    items = re.findall(r"^-\s+(.+?)(?=\n-\s|\Z)", block, re.MULTILINE | re.DOTALL)
    return [_clean(item.replace("\n", " ")) for item in items]


def _parse_skills(text: str) -> list[str]:
    """Extract skills with bold category labels preserved as HTML."""
    pattern = r"TECHNICAL SKILLS\s*\n(.*?)(?=\n[A-Z\s]{4,}\n|\Z)"
    match = re.search(pattern, text, re.DOTALL)
    if not match:
        return []
    block = match.group(1)
    items = re.findall(r"^-\s+(.+?)(?=\n-\s|\Z)", block, re.MULTILINE | re.DOTALL)
    result = []
    for item in items:
        item = _clean(item.replace("\n", " "))
        # Convert "Label: value" to "<strong>Label:</strong> value"
        item = re.sub(r"^([^:]+:)", r"<strong>\1</strong>", item)
        result.append(item)
    return result


def _parse_jobs(text: str) -> list[dict]:
    """Extract work experience entries."""
    pattern = r"WORK EXPERIENCE\s*\n(.*?)(?=\nEDUCATION|\Z)"
    match = re.search(pattern, text, re.DOTALL)
    if not match:
        return []

    block = match.group(1)

    # Split by job entries: lines that don't start with "-" and aren't blank
    job_blocks = re.split(r"\n(?=[A-Z][^\n-])", block)

    jobs = []
    for jblock in job_blocks:
        jblock = jblock.strip()
        if not jblock:
            continue
        lines = jblock.split("\n")
        # First line = company, second line = title
        company = lines[0].strip() if len(lines) > 0 else ""
        title = lines[1].strip() if len(lines) > 1 else ""
        bullets_text = "\n".join(lines[2:])
        bullets = re.findall(r"^-\s+(.+?)(?=\n-\s|\Z)", bullets_text, re.MULTILINE | re.DOTALL)
        bullets = [_clean(b.replace("\n", " ")) for b in bullets]

        if company:
            jobs.append({"company": company, "title": title, "bullets": bullets})

    return jobs
