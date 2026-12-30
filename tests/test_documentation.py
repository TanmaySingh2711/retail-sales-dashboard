"""The documents must match the project."""

import re
from pathlib import Path

import pytest
import verify_artifact

PROJECT = Path(__file__).resolve().parent.parent
DOCUMENTS = [PROJECT / "README.md", *sorted((PROJECT / "docs").glob("*.md"))]


def read(path):
    return path.read_text(encoding="utf-8")


def anchors(path):
    """Return the link names that GitHub makes from the headings."""
    headings = re.findall(r"^#+ (.+)$", read(path), re.MULTILINE)
    return {re.sub(r"[^\w\- ]", "", heading.lower()).replace(" ", "-") for heading in headings}


def without_spaces(code):
    """Remove comments and spaces, because the documents use another indent."""
    return re.sub(r"\s+", "", re.sub(r"//.*", "", code))


@pytest.mark.parametrize("document", DOCUMENTS, ids=lambda path: path.name)
def test_links_work(document):
    text = re.sub(r"```.*?```", "", read(document), flags=re.DOTALL)
    broken = []
    for link in re.findall(r"\]\(([^)]+)\)", text):
        if link.startswith("http"):
            continue
        name, _, anchor = link.partition("#")
        target = (document.parent / name).resolve() if name else document
        if not target.exists() or (anchor and anchor not in anchors(target)):
            broken.append(link)
    assert broken == []


@pytest.mark.parametrize(
    ("code_file", "document", "count"),
    [("measures.dax", "06_dax_measures.md", 23), ("formatting_measures.dax", "07_dashboard_design.md", 14)],
)
def test_dax_code_is_the_same(code_file, document, count):
    code = read(PROJECT / "powerbi" / "dax" / code_file).split("\nEVALUATE")[0]
    code = re.sub(r"//.*", "", code)
    measures = re.findall(r"MEASURE '_Measures'\[(.+?)\] =(.+?)(?=MEASURE '_Measures'|\Z)", code, re.DOTALL)
    blocks = re.findall(r"```dax\n(.+) =\n([^`]+)```", read(PROJECT / "docs" / document))
    expected = {name: without_spaces(body) for name, body in measures}
    assert len(expected) == count
    assert {name: without_spaces(body) for name, body in blocks} == expected


def test_folder_tree_is_complete():
    text = read(PROJECT / "docs" / "02_environment_setup.md")
    tree = re.search(r"```text\n(retail-sales-dashboard/.+?)```", text, re.DOTALL)[1]
    listed = set(re.findall(r"(?<![\w.])[\w.-]*\w\.[a-z]+\b|LICENSE|\.git(?:attributes|ignore)", tree))
    ignored = verify_artifact.SKIPPED_FOLDERS
    files = {
        path.name
        for path in PROJECT.rglob("*")
        if path.is_file()
        and not ignored & set(path.relative_to(PROJECT).parts)
        and path.name != verify_artifact.LOCAL_FILE
    }
    assert listed == files
