# GradePoint — Student SGPA & CGPA Calculator

GradePoint is an offline-first desktop app for tracking semesters, calculating weighted SGPA/CGPA, reviewing backlogs, and exporting academic reports. The interface uses CustomTkinter with a dark dashboard and a Matplotlib performance chart. Records are stored locally in SQLite.

## Requirements

- Python 3.10 or newer
- Tk support in the Python installation (needed by CustomTkinter)

## Install and run

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python main.py
```

On macOS or Linux, activate with `source .venv/bin/activate`, then run `python main.py`.

The local database is created at `%LOCALAPPDATA%\GradePoint\gradepoint.db` on Windows, or in the user's home directory under `GradePoint` when `LOCALAPPDATA` is unavailable. No network connection is needed after dependencies have been installed.

## Features

- Dashboard with latest SGPA, cumulative CGPA, percentage, backlog count, semester chart, and recent activity.
- Create, rename, and delete semesters. Add, edit, and delete subjects with positive credits and normalized letter grades.
- Default grade points: O 10, A+ 9, A 8, B+ 7, B 6, C 5, P 4, F 0.
- SGPA is `sum(credits × grade points) / sum(credits)`. CGPA is calculated directly across all subject records, avoiding rounded semester SGPA values.
- Percentage is `CGPA × multiplier` (default 9.5). Configure the multiplier to match your university's official formula.
- Automatically updated backlog report for F grades.
- CSV and PDF reports, optional demo data, student name setting, editable grade points, and confirmed record reset.

## Tests

Run the automated test suite with:

```powershell
python -m unittest discover -s tests -v
```

## Project map

- `main.py` — application entry point.
- `core/calculations.py` — grade points, SGPA, CGPA, percentage, and backlog calculations.
- `core/validation.py` — subject entry validation and grade normalization.
- `core/database.py` — SQLite schema and CRUD operations.
- `core/export.py` — CSV and PDF report generation.
- `ui/app.py` — CustomTkinter dashboard, semester management, backlogs, and settings.
- `tests/test_gradepoint.py` — calculation, validation, and SQLite persistence tests.
