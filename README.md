# Python for Vision AI — Learning Roadmap

A **16-week practical learning roadmap** for developing the Python, computer vision and software engineering skills needed to build maintainable industrial vision systems.

**Repository:** `python-for-vision-roadmap`  
**Technology:** Python 3.10+, NumPy, OpenCV, Jupyter, PyQt, pytest, Ruff, mypy; advanced modules introduce YOLO/ONNX  
**Visibility:** Public  

[Tiếng Việt — Hướng dẫn đầy đủ](README.vi.md) · [16-week syllabus and rubric](SYLLABUS.md)

## Start here

1. Review [Python fundamentals](notebooks/00_basic_review.ipynb).
2. Complete the [diagnostic notebook](notebooks/00_diagnostic.ipynb) to choose your starting point.
3. Follow the weekly notebooks and complete each project's acceptance criteria.
4. Use the [syllabus](SYLLABUS.md) to track progress and assess work against the common rubric.

## Learning roadmap

| Weeks | Focus | Practical outcome |
| --- | --- | --- |
| 1–4 | Engineering Python | Modular inspection engine, file handling, tests, logging and concurrency |
| 5–9 | NumPy and OpenCV | Thresholding, morphology, geometric measurements and alignment |
| 10 | Calibration and robot offset | Coordinate mapping and error analysis |
| 11–13 | PyQt and industrial integration | Live camera GUI, ROI, recipes and PLC simulation |
| 14–15 | YOLO and deployment | Dataset splitting, model evaluation, ONNX and hybrid vision |
| 16 | Capstone | Complete vision inspection system with traceability and fault testing |

## Project workflow

Diagnostic → weekly theory and notebook → exercise and tests → measurable project checkpoint → capstone.

## Setup

Use the GitHub **Code** menu to copy the current clone URL, clone the repository, and open its root folder. Follow the environment and project-specific instructions below.

Use a Python 3.10+ virtual environment. The main requirements cover the core Python/OpenCV exercises and quality tools; individual notebooks may require optional libraries for advanced topics.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m pytest -q
```

Open the notebooks in an editor with Jupyter support or install JupyterLab into your environment:

```powershell
.\.venv\Scripts\python.exe -m pip install jupyterlab
.\.venv\Scripts\python.exe -m jupyterlab
```

On macOS/Linux, use `.venv/bin/python` instead of the Windows path.

## Repository structure

| Path | Contents |
| --- | --- |
| [notebooks/](notebooks/) | Diagnostic, basic review and 16 weekly curriculum notebooks |
| [modules/](modules/) | Concise theory, exercises and capstone brief |
| [Practise/OpenCV/](Practise/OpenCV/) | Additional OpenCV practice notebooks |
| [tools/](tools/) | Notebook generation tooling |
| [tests/](tests/) | Curriculum structure and notebook integrity tests |
| [SYLLABUS.md](SYLLABUS.md) | Weekly roadmap, rubric and definition of done |

## Study and engineering principles

- Document image shape, dtype, color space and coordinate conventions.
- Test edge cases and compare performance against a measurable baseline.
- Separate training, validation and test samples to avoid data leakage.
- Record reproducible experiments and explain trade-offs.
- Complete each module's acceptance criteria before progressing.

This is a learning repository, not a pre-certified production application. Its smoke tests check curriculum structure; they do not validate every exercise or external hardware integration.

## Regenerate notebooks

```bash
python tools/generate_notebooks.py
```

Run only when intentionally rebuilding the generated curriculum; review the resulting diff before committing.

## Verification checklist

Run the curriculum-structure tests and diagnostic notebook. Complete the weekly definition of done and record your own results; hardware and ML outcomes require independent validation.

These are recommended verification steps, not a claim that this README update executed builds, tests or device integration. Record the environment, inputs and observed results before relying on the project.

## License and attribution

No root-level license file was found during this review. Do not assume permission to redistribute; retain original credits and check licenses in nested projects, external libraries and assets.
