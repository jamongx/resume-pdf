"""Convert resume markdown to PDF using Playwright."""
import argparse
import asyncio
import os
import re
from datetime import date
from pathlib import Path

from dotenv import load_dotenv
from jinja2 import Environment, FileSystemLoader
from playwright.async_api import async_playwright

from resume.parser import parse_resume

PROJECT_ROOT = Path(__file__).resolve().parents[2]
load_dotenv(PROJECT_ROOT / ".env")

TEMPLATES_DIR = Path(__file__).parent / "templates"
OUTPUT_DIR = Path(os.environ.get("OUTPUT_DIR", "~/Downloads")).expanduser()


def _derive_slug(input_path: Path) -> str:
    """Derive a short company slug from the input filename.

    'Cover Letter & Resume - Patterson-UTI (Intermediate AI Developer (AI First)).md'
    → 'PattersonUTI'

    'Cover Letter & Resume - LodgeLink.md'
    → 'LodgeLink'

    '20260416_JasonYang_Resume_PulseMedica.md'
    → 'PulseMedica'

    'Job Description - Pulse Medica (Senior Software Developer).md'
    → 'PulseMedica'
    """
    stem = input_path.stem  # filename without extension
    # Strip known prefixes
    name = re.sub(r"^Cover Letter\s*&\s*Resume\s*-\s*", "", stem).strip()
    name = re.sub(r"^Job Description\s*-\s*", "", name).strip()
    name = re.sub(r"^\d{8}_[A-Za-z]+_(?:Resume|CoverLetter)_", "", name).strip()
    # Take only the part before the first "(" to drop job title
    name = re.split(r"\s*\(", name)[0].strip()
    # Remove special characters, collapse spaces to CamelCase
    words = re.split(r"[\s\-_]+", name)
    return "".join(w[0].upper() + w[1:] for w in words if w)


def _default_output(slug: str, kind: str) -> Path:
    today = date.today().strftime("%Y%m%d")
    return OUTPUT_DIR / f"{today}_JasonYang_{kind}_{slug}.pdf"


async def render_pdf(html: str, output_path: Path) -> None:
    async with async_playwright() as p:
        browser = await p.chromium.launch()
        page = await browser.new_page()
        await page.set_content(html, wait_until="networkidle")
        await page.pdf(
            path=str(output_path),
            format="Letter",
            margin={"top": "0.375in", "bottom": "0.375in", "left": "0.5in", "right": "0.5in"},
            print_background=True,
        )
        await browser.close()


def main():
    parser = argparse.ArgumentParser(description="Convert resume markdown to PDF")
    parser.add_argument(
        "--input",
        type=Path,
        required=True,
        help="Input markdown file (e.g. 'Cover Letter & Resume - CompanyName.md')",
    )
    parser.add_argument(
        "--output-resume",
        type=Path,
        default=None,
        help="Output resume PDF (default: ~/Downloads/YYYYMMDD_JasonYang_Resume_<Company>.pdf)",
    )
    parser.add_argument(
        "--output-cover-letter",
        type=Path,
        default=None,
        help="Output cover letter PDF (default: ~/Downloads/YYYYMMDD_JasonYang_CoverLetter_<Company>.pdf)",
    )
    args = parser.parse_args()

    slug = _derive_slug(args.input)
    output_resume = args.output_resume or _default_output(slug, "Resume")
    output_cover_letter = args.output_cover_letter or _default_output(slug, "CoverLetter")

    # Parse markdown
    data = parse_resume(args.input)

    env = Environment(loader=FileSystemLoader(str(TEMPLATES_DIR)), autoescape=False)

    # Generate resume PDF (without cover letter)
    resume_html = env.get_template("resume.html.j2").render(**{**data, "cover_letter_html": ""})
    asyncio.run(render_pdf(resume_html, output_resume))
    print(f"Resume PDF saved to: {output_resume}")

    # Generate cover letter PDF (if cover letter exists)
    if data["cover_letter_html"]:
        cl_html = env.get_template("cover_letter.html.j2").render(**data)
        asyncio.run(render_pdf(cl_html, output_cover_letter))
        print(f"Cover letter PDF saved to: {output_cover_letter}")


if __name__ == "__main__":
    main()
