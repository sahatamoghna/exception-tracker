from .base_tracker import BaseTracker

class CbgBankTracker(BaseTracker):
    def apply_tracking_logic(self):
        df = self.sheet_df.copy()
        backend = self.backend_df.copy()

        # map sheet columns case-insensitively
        sheet_cols     = {col.lower(): col for col in df.columns}
        payout_col     = sheet_cols.get("payout channel")
        trans_ref_col  = sheet_cols.get("trans ref")
        status_col_key = sheet_cols.get("status")

        if trans_ref_col is None:
            raise KeyError("CBG sheet missing a 'Trans Ref' column")
        if payout_col is None:
            raise KeyError("CBG sheet missing a 'Payout Channel' column")

        # ensure a status column exists
        if status_col_key is None:
            status_col_key = "status"
            df[status_col_key] = 0

        # map backend columns case-insensitively
        backend_cols          = {col.lower(): col for col in backend.columns}
        backend_ref_col       = backend_cols.get("transaction ref no.")
        backend_payout_col    = backend_cols.get("payout channel")

        if backend_ref_col is None:
            raise KeyError("Backend data missing 'Transaction REF No.' column")
        if backend_payout_col is None:
            raise KeyError("Backend data missing 'PayOut Channel' column")

        # only this value is “accepted” for CBG
        accepted = {"PAID-MDW-CBG"}

        flags = []
        for _, row in df.iterrows():
            tx = row[trans_ref_col]
            match = backend[backend[backend_ref_col] == tx]

            if not match.empty and match[backend_payout_col].iloc[0] in accepted:
                flags.append(1)
            else:
                flags.append(0)

        df[status_col_key] = flags
        return df
