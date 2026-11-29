import argparse
import time

from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

from email_assistant.pipeline import run_pipeline


TIMEZONE = ZoneInfo("Asia/Singapore")


def run_daily(schedule_time):

    target = datetime.strptime(
        schedule_time,
        "%H:%M"
    ).time()

    while True:

        now = datetime.now(TIMEZONE)

        next_run = datetime.combine(
            now.date(),
            target,
            tzinfo=TIMEZONE
        )

        if next_run <= now:
            next_run += timedelta(days=1)

        print(
            "Next scheduled run:",
            next_run.strftime("%Y-%m-%d %H:%M")
        )

        # Wait until scheduled time
        while True:

            remaining = (
                next_run - datetime.now(TIMEZONE)
            ).total_seconds()

            if remaining <= 0:
                break

            time.sleep(min(remaining, 60))

        run_pipeline()


def main():

    parser = argparse.ArgumentParser(
        description="Daily Email Assistant"
    )

    parser.add_argument(
        "--daily",
        type=str,
        default=None,
        help="Daily execution time, e.g. 20:00"
    )

    args = parser.parse_args()

    if args.daily is None:

        run_pipeline()

    else:

        run_daily(args.daily)


if __name__ == "__main__":

    try:
        main()

    except KeyboardInterrupt:
        print("\nEmail Assistant stopped.")