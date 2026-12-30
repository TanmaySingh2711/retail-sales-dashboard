"""The Power BI file must pass, and a changed copy must fail."""

import zipfile

import pytest
import verify_artifact as artifact

FIRST_PAGE = "2a2a211004c9e1a09811"
PAGES_JSON = "Report/definition/pages/pages.json"
PAGE_JSON = f"Report/definition/pages/{FIRST_PAGE}/page.json"


def failed_checks(report_file, theme_file=artifact.THEME_FILE):
    return [name for name, passed, _ in artifact.check_report(report_file, theme_file) if not passed]


def copy_report(target, changes):
    """Copy the .pbix file and change some of its parts."""
    with zipfile.ZipFile(artifact.REPORT_FILE) as old, zipfile.ZipFile(target, "w") as new:
        for name in old.namelist():
            data = old.read(name)
            if name in changes:
                before, after = changes[name]
                assert before in data
                data = data.replace(before, after)
            new.writestr(name, data)
        for name in set(changes) - set(old.namelist()):
            new.writestr(name, changes[name][1])
    return target


def test_real_report_passes():
    assert failed_checks(artifact.REPORT_FILE) == []


@pytest.mark.parametrize(
    ("part", "before", "after", "failed"),
    [
        (PAGE_JSON, b"Executive Overview", b"Page 1", "The 4 pages are in the right order"),
        (PAGES_JSON, f'"activePageName":"{FIRST_PAGE}"'.encode(), b'"activePageName":"productprofit0000004"',
         "The report opens on page 1"),
        ("DAXQueries/Query 1.dax", b"", b"EVALUATE Sales", "No saved test queries or bookmarks"),
        ("Report/definition/pages/x/visuals/x/visual.json", b"", b'{"Measure": {"Property": "Old Measure"}}',
         "Every measure on the pages is in the dax folder"),
        ("Notes.txt", b"", rb"C:\Us" + rb"ers\someone\file", "No private details in the .pbix"),
        ("Notes.txt", b"", ("some.one@" + "example.com").encode("utf-16-le"), "No private details in the .pbix"),
    ],
)
def test_changed_report_fails(tmp_path, part, before, after, failed):
    copy = copy_report(tmp_path / "copy.pbix", {part: (before, after)})
    assert failed in failed_checks(copy)


def test_unusable_report_fails(tmp_path):
    damaged = tmp_path / "damaged.pbix"
    damaged.write_bytes(artifact.REPORT_FILE.read_bytes()[:400000])
    assert failed_checks(damaged) == ["The file can be opened"]
    assert failed_checks(tmp_path / "missing.pbix") == ["The file can be opened"]
    with zipfile.ZipFile(tmp_path / "empty.pbix", "w"):
        pass
    assert failed_checks(tmp_path / "empty.pbix") == ["The file is complete"]


def test_other_theme_fails(tmp_path):
    theme = tmp_path / "theme.json"
    theme.write_text('{"name": "Other"}', encoding="utf-8")
    assert failed_checks(artifact.REPORT_FILE, theme) == ["The theme equals retail_theme.json"]


def test_private_detail_in_a_text_file_fails(tmp_path):
    (tmp_path / "notes.md").write_text("some.one@" + "example.com", encoding="utf-8")
    assert not artifact.check_text_files(tmp_path)[0][1]
