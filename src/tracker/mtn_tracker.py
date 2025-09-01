from .base_tracker import BaseTracker
import pandas as pd

class MtnTracker(BaseTracker):
    def apply_tracking_logic(self):
        df = self.sheet_df.copy()
        backend = self.backend_df.copy()

        sheet_cols = {c.lower(): c for c in df.columns}
        print("DEBUG ▶ MTN sheet columns:", sheet_cols)
        ref_col = sheet_cols.get("extracted reference")
        if ref_col is None:
            raise KeyError("MTN sheet missing 'Extracted Reference'")

        flag_col = "flag"
        if flag_col not in df.columns:
            df[flag_col] = 0
        old_flags = self.sheet_df.get(flag_col, pd.Series(0, index=df.index))
        df[flag_col] = 0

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

        be_cols = {c.lower(): c for c in backend.columns}
        be_ref = be_cols.get("transaction ref no.")
        be_pay = be_cols.get("payout channel")
        if be_ref is None or be_pay is None:
            raise KeyError("Backend missing required columns")
        print(f"DEBUG ▶ matching on {be_ref} → {be_pay}")

        accepted = {"paid-mdw-mtn", "paid-momo", "paid-mdw-mtn-remit","paid-mdw-mtn-disb"}

        flags, recents = [], []
        for idx, row in df.iterrows():
            key = row[ref_col]
            print(f"\n---\nRow {idx}: Extracted Reference={key!r}")

            match = backend[backend[be_ref] == key]
            if match.empty:
                new_recent = "Not found in Backend"
                new_flag = False
                print("❌ Not found in backend")
            else:
                payout = match[be_pay].iloc[0]
                norm = str(payout).strip().lower()
                print(f"→ backend PayOut Channel={payout!r}")
                if norm in accepted:
                    new_recent = "Found in Backend and Correct Payout Channel"
                    new_flag = True
                    print("✅ Correct payout channel")
                else:
                    new_recent = "Found in Backend but Wrong Payout Channel"
                    new_flag = False
                    print("❌ Wrong payout channel")

            if old_flags.iloc[idx] == 1 and not new_flag:
                print("🔒 Preserving old flag=1")
            combined_flag = bool(old_flags.iloc[idx] == 1) or new_flag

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
        print("\nFinished processing MTN sheet.")
        return df
