"""Tests that run without a Gemini key."""
import json
from types import SimpleNamespace

import pytest
from google.genai import errors

import ai_reviewer as ar


def changed_file(name, patch):
    return SimpleNamespace(filename=name, status="modified", patch=patch)


def fake_client(text=None, error=None):
    def generate_content(**kwargs):
        if error:
            raise error
        return SimpleNamespace(text=text)
    return SimpleNamespace(models=SimpleNamespace(generate_content=generate_content))


def test_parse_checks_cleans_and_removes_duplicates():
    assert ar.parse_checks(" Bugs, security,bugs ") == ["bugs", "security"]


@pytest.mark.parametrize("text", ["", " , ", "bugs,typos"])
def test_parse_checks_rejects_bad_input(text):
    with pytest.raises(ar.ReviewError):
        ar.parse_checks(text)


def test_build_diff_skips_binary_and_oversized_files():
    files = [changed_file("a.py", "+x = 1"), changed_file("logo.png", None),
             changed_file("huge.py", "x" * (ar.MAX_DIFF_CHARS + 1)), changed_file("b.py", "+y = 2")]
    diff, skipped = ar.build_diff(files)
    assert "a.py" in diff and "b.py" in diff
    assert skipped == ["logo.png", "huge.py"]


def test_instructions_include_only_selected_checks():
    text = ar.build_instructions(["security"])
    assert ar.CHECKS["security"] in text
    assert ar.CHECKS["style"] not in text


@pytest.mark.parametrize("code", sorted(ar.GEMINI_HELP))
def test_gemini_errors_get_a_clear_message(code):
    error = errors.APIError(code, {"error": {"message": "raw"}})
    with pytest.raises(ar.ReviewError) as caught:
        ar.review_diff(fake_client(error=error), "my-model", ["bugs"], "diff")
    assert str(caught.value) == ar.GEMINI_HELP[code].format(model="my-model")


def test_empty_review_is_an_error():
    with pytest.raises(ar.ReviewError):
        ar.review_diff(fake_client(text=""), "m", ["bugs"], "diff")


@pytest.fixture
def pull_request(monkeypatch, tmp_path):
    comments = []
    pr = SimpleNamespace(get_files=lambda: [changed_file("a.py", "+x = 1"), changed_file("i.png", None)],
                         create_issue_comment=comments.append)
    repo = SimpleNamespace(get_pull=lambda number: pr)
    monkeypatch.setattr(ar, "Github", lambda auth: SimpleNamespace(get_repo=lambda name: repo))
    event = tmp_path / "event.json"
    event.write_text(json.dumps({"repository": {"full_name": "o/r"}, "pull_request": {"number": 1}}))
    for name, value in {"GITHUB_EVENT_PATH": str(event), "INPUT_API_KEY": "k", "INPUT_GITHUB_TOKEN": "t",
                        "INPUT_MODEL": "m", "INPUT_CHECKS": "bugs"}.items():
        monkeypatch.setenv(name, value)
    return comments


def test_main_posts_one_comment_and_reports_skipped_files(monkeypatch, pull_request):
    monkeypatch.setattr(ar, "make_client", lambda key: fake_client(text="Looks good."))
    ar.main()
    assert len(pull_request) == 1
    assert "Looks good." in pull_request[0] and "1 file(s)" in pull_request[0]


def test_long_reviews_are_cut_below_the_github_limit(monkeypatch, pull_request):
    monkeypatch.setattr(ar, "make_client", lambda key: fake_client(text="x" * 100_000))
    ar.main()
    assert len(pull_request[0]) < 65_536
