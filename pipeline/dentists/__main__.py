"""uv run -m dentists update | build"""

import argparse
import json
import sys

from .checks import Failed
from .paths import DATA


def update(options: argparse.Namespace) -> None:
    from .backtest import backtest
    from .ranking import rank
    from .tables import load, override
    from .update import update as fetch

    if not fetch(options.accept_reissues):
        print("Nothing new from NHSBSA")
        return
    con = load()
    con.execute("CREATE TEMP TABLE homes AS SELECT code, postcode, active FROM practices")
    now = con.execute("SELECT max(month) FROM activity").fetchone()[0]
    released = con.execute("SELECT max(last) FROM codes").fetchone()[0]
    rank(con, now.isoformat(), released.isoformat(), override("shared"))
    result = backtest(con)
    (DATA / "backtest.json").write_text(json.dumps(result, indent=2) + "\n")
    print(f"Our picks grew {result['top']}% of the time, nearest three {result['nearest']}%")


def build(_: argparse.Namespace) -> None:
    from .build import build as run

    run()


def main() -> None:
    parser = argparse.ArgumentParser(prog="dentists", description="The data behind the site")
    commands = parser.add_subparsers(required=True)
    command = commands.add_parser("update", help="fetch whatever NHSBSA has published since")
    command.add_argument("--accept-reissues", action="store_true", help="take a big correction")
    command.set_defaults(run=update)
    commands.add_parser("build", help="make the files the site needs").set_defaults(run=build)
    options = parser.parse_args()
    try:
        options.run(options)
    except Failed as problem:
        sys.exit(f"Stopped: {problem}")


if __name__ == "__main__":
    main()
