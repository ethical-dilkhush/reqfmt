from reqfmt import (
    Requirement,
    _dedupe,
    _parse_requirements,
    diff_requirements,
    format_requirements,
    main,
)


def test_parse_requirements_blank_comment_unknown():
    text = "\n# header\n-f ./local.txt\nrequests==2.0\n"
    reqs = _parse_requirements(text)
    assert [r.line_type for r in reqs] == ["blank", "comment", "unknown", "req"]


def test_format_requirements_sort_and_dedupe():
    text = "requests==2.0\nDjango>=3.0\nrequests==2.0\nflask\n"
    formatted = format_requirements(text)
    expected = "django>=3.0\nflask\nrequests==2.0\n"
    assert formatted == expected


def test_format_requirements_no_sort():
    text = "Django>=3.0\nrequests==2.0\n"
    formatted = format_requirements(text, sort=False)
    assert formatted == "django>=3.0\nrequests==2.0\n"


def test_format_requirements_drop_comments():
    text = "requests==2.0  # web\nDjango>=3.0 # backend\n"
    formatted = format_requirements(text, drop_comments=True)
    assert "#" not in formatted
    assert "requests==2.0" in formatted
    assert "django>=3.0" in formatted


def test_format_requirements_whitespace_and_extras():
    text = "Django [ bcrypt ] >= 3.0\nFlask [ tests ] == 2.1\n\n\n"
    formatted = format_requirements(text)
    assert "django[bcrypt]>= 3.0" in formatted
    assert "flask[tests]== 2.1" in formatted
    assert formatted.startswith("django[bcrypt]>= 3.0")


def test_dedupe_keeps_first():
    reqs = [
        Requirement(sort_key="a", raw="a==1", line_type="req"),
        Requirement(sort_key="a", raw="a==1", line_type="req"),
        Requirement(sort_key="b", raw="b==1", line_type="req"),
    ]
    unique = _dedupe(reqs)
    assert [r.raw for r in unique if r.line_type == "req"] == ["a==1", "b==1"]


def test_diff_requirements_no_changes():
    assert diff_requirements("a==1\nb==2\n", "a==1\nb==2\n") == "No changes."


def test_diff_requirements_reports_changes():
    diff = diff_requirements("a==1\n", "b==2\n")
    assert "L1" in diff
    assert "a==1" in diff
    assert "b==2" in diff


def test_main_check_clean_exit_zero(tmp_path):
    req_file = tmp_path / "requirements.txt"
    req_file.write_text("requests==2.0\n")
    assert main([str(req_file), "--check"]) == 0


def test_main_check_dirty_exit_one(tmp_path):
    req_file = tmp_path / "requirements.txt"
    req_file.write_text("zlib==1.0\na==1\n")
    assert main([str(req_file), "--check"]) == 1


def test_main_missing_file_exit_one(tmp_path):
    assert main([str(tmp_path / "missing.txt")]) == 1


def test_main_diff_output(tmp_path):
    req_file = tmp_path / "requirements.txt"
    req_file.write_text("requests==2.0\n")
    assert main([str(req_file), "--diff"]) == 0


def test_main_no_sort_normalizes_without_reorder(tmp_path):
    req_file = tmp_path / "requirements.txt"
    req_file.write_text("Django>=3.0\nrequests==2.0\n")
    assert main([str(req_file), "--no-sort"]) == 0
    assert req_file.read_text() == "django>=3.0\nrequests==2.0\n"
