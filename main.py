#!/usr/bin/env python3
import sys
from src.cli import parse_args
from src.utils import read_backend_file, read_exception_tracker, write_exception_tracker
from src.tracker import BANK_TRACKERS

def main():
    args = parse_args()

    if args.load:
        load_exceptions(args.partners)

    if args.track:
        backend_df = read_backend_file()
        sheets     = read_exception_tracker()  # dict: {sheet_name: DataFrame}
        updated    = {}

        # determine which sheets to update
        if args.partners:
            wanted = {p.lower() for p in args.partners}
        else:
            wanted = set(s.lower() for s in sheets.keys())

        for partner, sheet_df in sheets.items():
            if partner.lower() not in wanted:
                # skip any sheet not requested
                continue

            Tracker = BANK_TRACKERS.get(partner.lower())
            if not Tracker:
                print(f"[WARN] No tracker for '{partner}', skipping.")
                updated[partner] = sheet_df
                continue

            updated[partner] = Tracker(sheet_df, backend_df).apply_tracking_logic()
            print(f"[OK] Tracked '{partner}'")

        if not updated:
            print("[INFO] No sheets matched your --track list; nothing done.")
            return

        write_exception_tracker(updated)

if __name__ == "__main__":
    main()
