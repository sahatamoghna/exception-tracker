from .base_tracker import BaseTracker

class GtBankTracker(BaseTracker):
    def apply_tracking_logic(self):
        # Work on copies of the DataFrames
        df = self.sheet_df.copy()
        backend = self.backend_df.copy()

        # 1) Identify GTBank-sheet columns (case-insensitive)
        sheet_cols = {col.lower(): col for col in df.columns}
        payout_col = sheet_cols.get("payout channel")
        trans_ref_col = sheet_cols.get("trans ref")
        status_col   = sheet_cols.get("status")

        if trans_ref_col is None:
            raise KeyError("GTBank sheet missing a 'Trans Ref' column")
        if payout_col is None:
            raise KeyError("GTBank sheet missing a 'Payout Channel' column")

        # 2) Ensure a status column exists (we’ll overwrite it)
        if status_col is None:
            status_col = "status"
            df[status_col] = 0

        # 3) Identify backend-file columns
        backend_cols        = {col.lower(): col for col in backend.columns}
        backend_trans_ref   = backend_cols.get("transaction ref no.")
        backend_payout_chan = backend_cols.get("payout channel")

        if backend_trans_ref is None:
            raise KeyError("Backend data missing 'Transaction REF No.' column")
        if backend_payout_chan is None:
            raise KeyError("Backend data missing 'PayOut Channel' column")

        # 4) Set of accepted payout channels
        accepted = {
            "PAID-MDW-GT",
            "PAID VIA GT BANK",
            "ACH",
            "GT direct 112"
        }

        # 5) For each exception row, look up in backend and mark status
        status_flags = []
        for _, row in df.iterrows():
            tx = row[trans_ref_col]
            match = backend[backend[backend_trans_ref] == tx]

            if not match.empty and match[backend_payout_chan].iloc[0] in accepted:
                status_flags.append(1)
            else:
                status_flags.append(0)

        df[status_col] = status_flags
        return df
