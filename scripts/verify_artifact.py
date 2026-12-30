"""Check the finished Power BI file without opening Power BI.

A .pbix file is a zip file. This script checks the readable parts of it.
The data model inside is compressed, so its numbers cannot be checked here.
Run from the project folder: python scripts/verify_artifact.py
"""

import json
import re
import sys
import zipfile
from pathlib import Path

PROJECT = Path(__file__).resolve().parent.parent
REPORT_FILE = PROJECT / "powerbi" / "retail_sales_dashboard.pbix"
THEME_FILE = PROJECT / "powerbi" / "retail_theme.json"

PAGES = ["Executive Overview", "Store Performance", "Target Tracking", "Product and Profit"]
VISUALS = 68
PAGES_FOLDER = "Report/definition/pages/"

# Windows user folders, email addresses and private keys must never be public.
PRIVATE = {
    "user folder": re.compile(r"[a-z]:[\\/]+users[\\/]+\w", re.IGNORECASE),
    "email address": re.compile(r"[\w.+-]+@[\w-]+\.(com|in|org|net)\b", re.IGNORECASE),
    "private key": re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY"),
}
TEXT_FILES = {".md", ".py", ".dax", ".pq", ".json", ".toml", ".txt", ".yml", ".csv"}
SKIPPED_FOLDERS = {".git", ".venv", ".pytest_cache", ".ruff_cache", "__pycache__"}


def read_json(data):
    """Turn the bytes of a JSON file into Python values."""
    return json.loads(data.decode("utf-8-sig"))


def find_private(data):
    """List the kinds of private details in the bytes of one file."""
    texts = [data.decode("utf-8", "ignore")]
    # Power BI stores some parts as UTF-16. Text can start at an even or odd byte.
    texts += [data[start:].decode("utf-16-le", "ignore") for start in (0, 1)]
    return [name for name, rule in PRIVATE.items() if any(rule.search(text) for text in texts)]


def check_report(report_file, theme_file):
    """Return a list of (check, passed, detail) for the .pbix file."""
    with zipfile.ZipFile(report_file) as archive:
        damaged = archive.testzip()
        parts = {name: archive.read(name) for name in archive.namelist()}

    order = read_json(parts[PAGES_FOLDER + "pages.json"])
    page_files = [name for name in parts if re.fullmatch(PAGES_FOLDER + "[^/]+/page.json", name)]
    pages = {name.split("/")[-2]: read_json(parts[name]) for name in page_files}
    names = [pages[page]["displayName"] for page in order["pageOrder"]]
    hidden = [page["displayName"] for page in pages.values() if "visibility" in page]
    visuals = [name for name in parts if name.endswith("/visual.json")]
    themes = [read_json(data) for name, data in parts.items() if "/RegisteredResources/" in name]
    test_parts = [name for name in parts if re.search("daxquer|tmdlscript|bookmark", name.lower())]
    # The data model is compressed, so random bytes there could look like text.
    private = [
        f"{name}: {kind}"
        for name, data in parts.items()
        if name != "DataModel"
        for kind in find_private(data)
    ]
    return [
        ("The file is complete", damaged is None and bool(parts.get("DataModel")), ""),
        ("The 4 pages are in the right order", names == PAGES, ", ".join(names)),
        ("No extra or hidden pages", len(pages) == len(PAGES) and not hidden, ""),
        ("The report opens on page 1", order["activePageName"] == order["pageOrder"][0], ""),
        ("Number of visuals", len(visuals) == VISUALS, f"{len(visuals)} of {VISUALS}"),
        ("The theme equals retail_theme.json", themes == [read_json(theme_file.read_bytes())], ""),
        ("No saved test queries or bookmarks", not test_parts, ", ".join(test_parts)),
        ("No private details in the .pbix", not private, ", ".join(private)),
    ]


def check_text_files(folder):
    """Look for private details in the text files of the project."""
    private = []
    for path in sorted(folder.rglob("*")):
        relative = path.relative_to(folder)
        if SKIPPED_FOLDERS & set(relative.parts) or path.suffix not in TEXT_FILES:
            continue
        for kind in find_private(path.read_bytes()):
            private.append(f"{relative.as_posix()}: {kind}")
    return [("No private details in the text files", not private, ", ".join(private))]


def main():
    """Print every check. Stop with an error code if one of them fails."""
    checks = check_report(REPORT_FILE, THEME_FILE) + check_text_files(PROJECT)
    for name, passed, detail in checks:
        print(f"{'PASS' if passed else 'FAIL'}  {name}  {detail}".rstrip())
    failed = sum(not passed for _, passed, _ in checks)
    print(f"\n{len(checks) - failed} PASS, {failed} FAIL")
    if failed:
        sys.exit(1)


if __name__ == "__main__":
    main()
