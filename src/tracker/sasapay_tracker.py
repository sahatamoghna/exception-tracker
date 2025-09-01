# src/tracker/sasapay_tracker.py
from .base_tracker import BaseTracker
import pandas as pd

class SasapayTracker(BaseTracker):
    def apply_tracking_logic(self):
        df = self.sheet_df.copy()
        backend = self.backend_df.copy()

        # 1) map sheet columns case-insensitively
        sheet_cols = {c.lower(): c for c in df.columns}
        print("DEBUG ▶ Sasapay sheet columns:", sheet_cols)
        ref_col = sheet_cols.get("merchant reference")
        if ref_col is None:
            raise KeyError("Sasapay sheet missing 'Merchant Reference' column")
        print(f"DEBUG ▶ using ref_col = '{ref_col}'")

        # 2) ensure 'flag' exists; preserve old flags
        flag_col = "flag"
        if flag_col not in df.columns:
            df[flag_col] = 0
        old_flags = self.sheet_df.get(flag_col, pd.Series(0, index=df.index))
        df[flag_col] = 0

        # 3) prepare Recent Status column
        recent_col = "Recent Status"
        df[recent_col] = ""
        old_recents = self.sheet_df.get(
            recent_col,
            pd.Series("Not found in Backend", index=df.index)
        )
        order_map = {
            "Not found in Backend": 1,
            "Found in Backend but Wrong Payout Channel": 2,
            "Found in Backend and Correct Payout Channel": 3
        }

        # 4) map backend columns case-insensitively
        be_cols = {c.lower(): c for c in backend.columns}
        be_ref = be_cols.get("payangel payout ref no.")
        be_pay = be_cols.get("payout channel")
        if be_ref is None or be_pay is None:
            raise KeyError("Backend missing 'Payangel PAYOUT REF No.' or 'PayOut Channel'")
        print(f"DEBUG ▶ matching on {be_ref} → {be_pay}")

        # 5) accepted payout channel
        accepted = {"paid-mdw-sasa"}
        print("DEBUG ▶ accepted payout channels:", accepted)

        # 6) row-by-row logic
        flags, recents = [], []
        for idx, row in df.iterrows():
            key = row[ref_col]
            print(f"\n---\nRow {idx}: Merchant Reference = {key!r}")

            match = backend[backend[be_ref] == key]
            if match.empty:
                new_recent = "Not found in Backend"
                new_flag = False
                print("❌ Not found in backend")
            else:
                payout = match[be_pay].iloc[0]
                norm = str(payout).strip().lower()
                print(f"→ backend PayOut Channel = {payout!r}")
                if norm in accepted:
                    new_recent = "Found in Backend and Correct Payout Channel"
                    new_flag = True
                    print("✅ Correct payout channel")
                else:
                    new_recent = "Found in Backend but Wrong Payout Channel"
                    new_flag = False
                    print("❌ Wrong payout channel")

            # preserve any prior flag=1
            if old_flags.iloc[idx] == 1 and not new_flag:
                print("🔒 Preserving old flag=1")
            combined_flag = bool(old_flags.iloc[idx] == 1) or new_flag

            # preserve monotonic Recent Status
            old_stage = order_map.get(old_recents.iloc[idx], 1)
            new_stage = order_map[new_recent]
            if new_stage < old_stage:
                chosen_recent = old_recents.iloc[idx]
                print("🔒 Preserving old Recent Status")
            else:
                chosen_recent = new_recent

            flags.append(int(combined_flag))
            recents.append(chosen_recent)

        df[flag_col] = flags
        df[recent_col] = recents

        print("\nFinished processing Sasapay sheet.")
        return df
