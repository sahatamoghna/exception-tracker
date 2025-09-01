# src/tracker/rafiki_tracker.py
from .base_tracker import BaseTracker
import pandas as pd

class RafikiTracker(BaseTracker):
    def apply_tracking_logic(self):
        df = self.sheet_df.copy()
        backend = self.backend_df.copy()

        # 1) map sheet columns
        sheet_cols = {c.lower(): c for c in df.columns}
        print("DEBUG ▶ Rafiki sheet columns:", sheet_cols)
        ref_col = sheet_cols.get("custom_id")
        if ref_col is None:
            raise KeyError("Rafiki sheet missing 'custom_id' column")

        # 2) prepare flag
        flag_col = "flag"
        if flag_col not in df.columns:
            df[flag_col] = 0
        old_flags = self.sheet_df.get(flag_col, pd.Series(0, index=df.index))
        df[flag_col] = 0

        # 3) prepare Recent Status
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

        # 4) map backend columns (case-insensitive)
        be_cols = {c.lower(): c for c in backend.columns}
        be_payout_ref = be_cols.get("payangel payout ref no.")
        be_cko_ref    = be_cols.get("payangel cko ref no.")
        be_pay        = be_cols.get("payout channel")
        if not all([be_payout_ref, be_cko_ref, be_pay]):
            raise KeyError("Backend missing one of 'Payangel PAYOUT REF No.', 'Payangel CKO REF No.' or 'PayOut Channel'")
        print(f"DEBUG ▶ checking backend refs {be_payout_ref} & {be_cko_ref} → payout {be_pay}")

        # 5) accepted payout
        accepted = {"paid-mdw-rafiki"}

        flags, recents = [], []
        for idx, row in df.iterrows():
            key = row[ref_col]
            print(f"\n---\nRow {idx}: custom_id={key!r}")

            # try payout_ref first, then cko_ref
            match = backend[backend[be_payout_ref] == key]
            source = be_payout_ref
            if match.empty:
                match = backend[backend[be_cko_ref] == key]
                source = be_cko_ref

            if match.empty:
                new_recent = "Not found in Backend"
                new_flag = False
                print(f"❌ Not found in backend (neither {be_payout_ref} nor {be_cko_ref})")
            else:
                payout = match[be_pay].iloc[0]
                norm = str(payout).strip().lower()
                print(f"→ matched via {source}, backend PayOut Channel={payout!r}")
                if norm in accepted:
                    new_recent = "Found in Backend and Correct Payout Channel"
                    new_flag = True
                    print("✅ Correct payout channel")
                else:
                    new_recent = "Found in Backend but Wrong Payout Channel"
                    new_flag = False
                    print("❌ Wrong payout channel")

            # combine flags (preserve old=1)
            if old_flags.iloc[idx] == 1 and not new_flag:
                print("🔒 Preserving old flag=1")
            combined_flag = bool(old_flags.iloc[idx] == 1) or new_flag

            # combine Recent Status (monotonic)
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
        print("\nFinished processing Rafiki sheet.")
        return df
