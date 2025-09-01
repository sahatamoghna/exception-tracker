import json
from datetime import datetime, timedelta
from pathlib import Path

import pandas as pd
from openpyxl import load_workbook
import mysql.connector

EXCEPTION_TRACKER_PATH = r"C:\Users\tamog\PAYINC GROUP\Mawuli Ahiableame PAYINC GROUP - Exception Tracker\exception_tracker.xlsx"

class EXTracker:
    def __init__(self, path: str | None = None):
        """
        Simple helper if you need workbook-level access elsewhere.
        Backups are intentionally disabled per new requirement.
        """
        self.path = path or EXCEPTION_TRACKER_PATH
        self.wb = load_workbook(self.path)

    def sheets(self):
        return self.wb.sheetnames[1:]  # skip Summary

    def read_sheet(self, name):
        return pd.read_excel(self.path, sheet_name=name)

    def write_sheet(self, name, df: pd.DataFrame):
        with pd.ExcelWriter(self.path, engine="openpyxl", mode="a", if_sheet_exists="replace") as writer:
            df.to_excel(writer, sheet_name=name, index=False)

    def save(self):
        self.wb.save(self.path)

def read_exception_tracker() -> dict[str, pd.DataFrame]:
    """
    Returns a dict: {sheet_name: DataFrame} for all partner sheets,
    skipping the 'Summary' sheet.
    """
    path = EXCEPTION_TRACKER_PATH
    xl = pd.ExcelFile(path)
    return {
        sh: xl.parse(sh)
        for sh in xl.sheet_names
        if sh.lower() != "summary"
    }


def write_exception_tracker(sheets_dict: dict[str, pd.DataFrame]) -> None:
    """
    Overwrite/replace only the provided sheets in the master workbook.
    No archive/backup is created (per requirement).
    """
    path = EXCEPTION_TRACKER_PATH
    if not Path(path).is_file():
        raise FileNotFoundError(
            f"Exception tracker not found at '{path}'. "
            f"Update EXCEPTION_TRACKER_PATH in src/utils.py."
        )

    # Open once and replace targeted sheets in-place.
    with pd.ExcelWriter(path, engine="openpyxl", mode="a", if_sheet_exists="replace") as writer:
        for name, df in sheets_dict.items():
            df.to_excel(writer, sheet_name=name, index=False)

    print(f"[OK] Written {len(sheets_dict)} sheets to {path}")


def load_sqltools_config(vscode_dir: str = ".vscode") -> dict:
    settings_path = Path(vscode_dir) / "settings.json"
    if not settings_path.is_file():
        raise FileNotFoundError(f"{settings_path} not found")

    with settings_path.open("r", encoding="utf-8") as f:
        settings = json.load(f)

    conns = settings.get("sqltools.connections", [])
    if not conns:
        raise KeyError("No 'sqltools.connections' found in settings.json")

    conn = conns[0]
    return {
        "host":     conn["server"],
        "port":     conn.get("port", 3306),
        "user":     conn["username"],
        "password": conn["password"],
        "database": conn["database"],
    }


def read_backend_file() -> pd.DataFrame:
    """
    Load the last 90 days of MINI transactions directly from the DB,
    using your SQLTools settings.json for credentials.
    """
    cfg = load_sqltools_config()
    cutoff = (datetime.now() - timedelta(days=365)).date()

    conn = mysql.connector.connect(
        host=cfg["host"],
        port=cfg["port"],
        user=cfg["user"],
        password=cfg["password"],
        database=cfg["database"]
    )

    sql = """
    SELECT
      ut.id                                 AS `Transaction ID`,
      ut.payangel_first_ref_number          AS `Payangel CKO REF No.`,
      ut.payangel_ref_number                AS `Payangel PAYOUT REF No.`,
      ut.reference_number                   AS `Transaction REF No.`,
      ut.transaction_status                 AS `Transaction Status`,
      ut.created_date                       AS `Created Date`,
      COALESCE(bdt.status, mmt.status, cct.processing_bank) AS `PayOut Channel`
    FROM payangel_smoke.tbl_user_transactions AS ut
    LEFT JOIN payangel_smoke.tbl_bank_deposit_transactions AS bdt
      ON bdt.transaction_id = ut.id
    LEFT JOIN payangel_smoke.tbl_cash_collection_transactions AS cct
      ON cct.transaction_id = ut.id
    LEFT JOIN (
      SELECT
        transaction_id,
        SUBSTRING_INDEX(
          GROUP_CONCAT(status ORDER BY created_at DESC),
          ',', 1
        ) AS status
      FROM payangel_smoke.tbl_mobile_money_transactions
      GROUP BY transaction_id
    ) AS mmt
      ON mmt.transaction_id = ut.id
    WHERE DATE(ut.created_date) >= %s
    ORDER BY ut.created_date DESC
    """

    df = pd.read_sql(sql, conn, params=[cutoff])
    conn.close()

    print(f"[OK] Loaded {len(df)} rows from DB since {cutoff}")
    return df
