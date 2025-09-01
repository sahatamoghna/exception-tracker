

# Exception Tracker Automation

Exception Tracker Automation is a Python tool that reconciles backend transactions with an Excel-based tracker.
It applies partner-specific tracking logic, updates the workbook, and streamlines monitoring of unresolved exceptions.

---

## Features

* Command-line interface (`--load` or `--track`) for flexible execution.
* Connects directly to a MySQL backend using VS Code SQLTools configuration.
* Partner-specific tracking logic (e.g., CBG Bank, UBA Bank, Fidelity, MTN, Terrapay, etc.).
* Automatically updates partner sheets in Excel while preserving the **Summary** sheet.
* Modular design makes it easy to add new partners.
* Built on **pandas** and **openpyxl** for reliable data handling.

---

## Project Structure

```
exception-tracker/
│── main.py                 # Entry point with CLI commands
│── src/
│   ├── cli.py              # Command-line argument parser
│   ├── utils.py            # DB connection, Excel I/O, config helpers
│   ├── tracker/
│   │   ├── base_tracker.py # Abstract base tracker
│   │   ├── cbgbank_tracker.py
│   │   ├── ubabank_tracker.py
│   │   ├── ... (other partner trackers)
│   │   └── __init__.py     # Registry of BANK_TRACKERS
│── requirements.txt
```

---

## Installation

1. Clone the repository.
2. Configure:

   * Ensure `.vscode/settings.json` contains SQLTools connection details.
   * Update `EXCEPTION_TRACKER_PATH` in `src/utils.py` with the full path to your `exception_tracker.xlsx`.

---

## Usage

* **Load new exceptions (placeholder):**

  ```bash
  python main.py --load [partners...]
  ```

* **Track exceptions with backend data:**

  ```bash
  python main.py --track [partners...]
  ```

Examples:

```bash
python main.py --track cbgbank ubabank
python main.py --track      # track all partners
```

---

## Adding a New Partner

1. Create a new tracker in `src/tracker/` that inherits from `BaseTracker`.
2. Implement `apply_tracking_logic()` with partner-specific rules.
3. Register the class in `src/tracker/__init__.py` under `BANK_TRACKERS`.

---

## Dependencies

* Python 3.10+
* pandas
* openpyxl
* mysql-connector-python

---

## Notes

* Backups of the Excel tracker are intentionally **disabled**.
* The **Summary** sheet is preserved and skipped during updates.

---

## Example Output

```
[OK] Loaded 10234 rows from DB since 2024-09-01
[OK] Tracked 'cbgbank'
[OK] Tracked 'ubabank'
[WARN] No tracker for 'xyzbank', skipping.
[OK] Written 2 sheets to C:\...\exception_tracker.xlsx
```

---
