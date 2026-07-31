from pathlib import Path
import json


def test_curriculum_has_theory_and_exercises() -> None:
    root = Path(__file__).parents[1]
    learning_modules = [
        path for path in (root / "modules").iterdir() if path.name[:2].isdigit() and path.name != "09_capstone"
    ]
    assert len(learning_modules) >= 9
    for module in learning_modules:
        assert (module / "theory.md").is_file(), module
        assert (module / "exercises.md").is_file(), module


def test_notebook_curriculum_is_valid_and_complete() -> None:
    root = Path(__file__).parents[1]
    notebooks = sorted((root / "notebooks").glob("*.ipynb"))
    assert len(notebooks) == 18
    for path in notebooks:
        payload = json.loads(path.read_text(encoding="utf-8"))
        assert payload["nbformat"] == 4
        text = "".join("".join(cell.get("source", [])) for cell in payload["cells"])
        assert "Bài tập" in text or path.name.startswith("00_")
        assert "Acceptance" in text or path.name.startswith("00_")


def test_diagnostic_explains_pipeline_and_assessment_contract() -> None:
    root = Path(__file__).parents[1]
    path = root / "notebooks" / "00_diagnostic.ipynb"
    payload = json.loads(path.read_text(encoding="utf-8"))
    text = "".join("".join(cell.get("source", [])) for cell in payload["cells"])

    required_sections = [
        "Lý thuyết từng stage",
        "Data contract và decision table",
        "Bài tập triển khai",
        "Test bắt buộc",
        "Đánh giá định lượng và hiệu năng",
        "Logging và error policy",
        "Rubric 100 điểm",
        "Evidence cần nộp",
    ]
    required_stages = [
        "`enumerate`",
        "`safe read`",
        "`grayscale`",
        "`blur`",
        "`threshold`",
        "`contour`",
        "`filter`",
        "`center/angle`",
        "`decision`",
        "`overlay`",
        "`CSV`",
    ]

    for marker in required_sections + required_stages:
        assert marker in text, marker
    assert "UNKNOWN/READ_ERROR" in text
    assert "MULTIPLE_OBJECTS" in text
