import re
import html

from bs4 import BeautifulSoup


def clean_text(text: str) -> str:

    # 1. Decode HTML entities
    text = html.unescape(text)

    # 2. Remove invisible characters
    text = re.sub(
        r"[\u034f\u200b-\u200d\u2060\ufeff]",
        "",
        text
    )

    # 3. Normalize line breaks
    text = text.replace("\r\n", "\n")
    text = text.replace("\r", "\n")

    # 4. Normalize whitespace
    text = re.sub(r"[^\S\n]+", " ", text)

    # 5. Remove spaces around line breaks
    text = re.sub(r" *\n *", "\n", text)

    # 6. Remove excessive blank lines
    text = re.sub(r"\n{3,}", "\n\n", text)

    return text.strip()

def prepare_for_triage(text: str) -> str:

    # Remove CSS link tags
    text = re.sub(
        r"<link\b[^>]*>",
        "",
        text,
        flags=re.IGNORECASE
    )

    # Replace URLs with placeholders
    text = re.sub(
        r"https?://[^\s<>]+",
        "[URL]",
        text
    )

    return clean_text(text)

def html_to_text(html_content: str) -> str:

    soup = BeautifulSoup(
        html_content,
        "html.parser"
    )

    for tag in soup(["script", "style", "head"]):
        tag.decompose()

    text = soup.get_text(
        separator="\n",
        strip=True
    )

    return clean_text(text)