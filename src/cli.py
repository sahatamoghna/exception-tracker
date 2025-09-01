import argparse

def parse_args():
    p = argparse.ArgumentParser(description="Exception Tracker Automation")
    grp = p.add_mutually_exclusive_group(required=True)
    grp.add_argument(
        '-t', '--load', action='store_true',
        help="Load new exception files into the tracker"
    )
    grp.add_argument(
        '--track', action='store_true',
        help="Run the CE-team tracking logic"
    )

    p.add_argument(
        'partners', nargs='*', default=[],
        help="List of banking partner codes (e.g. cbgbank, ubabank). Use none for all when loading."
    )
    return p.parse_args()
