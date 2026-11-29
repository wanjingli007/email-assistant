from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo


REPORT_DIR = (
    Path(__file__).resolve().parent.parent
    / "reports"
)


def generate_digest(records):

    groups = {
        "respond": [],
        "notify": [],
        "ignore": []
    }

    # 1. Group emails by classification
    for record in records:

        category = record["classification"]

        groups[category].append(record)

    now = datetime.now(
        ZoneInfo("Asia/Singapore")
    )

    # 2. Generate report header
    lines = [
        "DAILY EMAIL DIGEST",
        now.strftime("%Y-%m-%d %H:%M"),
        "=" * 50,
        f"Total new emails: {len(records)}",
        f"Need reply: {len(groups['respond'])}",
        f"Notifications: {len(groups['notify'])}",
        f"Ignored: {len(groups['ignore'])}",
        ""
    ]

    titles = {
        "respond": "EMAILS REQUIRING A REPLY",
        "notify": "IMPORTANT NOTIFICATIONS",
        "ignore": "IGNORED EMAILS"
    }

    # 3. Generate category sections
    for category in ["respond", "notify", "ignore"]:

        lines.append(titles[category])
        lines.append("-" * 50)

        if not groups[category]:
            lines.append("No emails.")
            lines.append("")
            continue

        for i, record in enumerate(
            groups[category],
            start=1
        ):

            lines.append(
                f"{i}. {record['subject']}"
            )

            lines.append(
                f"From: {record['author']}"
            )

            if category != "ignore":

                lines.append(
                    f"Preview: {record['preview']}"
                )

            lines.append("")

    return "\n".join(lines)


def save_digest(records):

    REPORT_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    report = generate_digest(records)

    output_path = REPORT_DIR / "latest.txt"

    temp_path = REPORT_DIR / "latest.tmp"

    temp_path.write_text(
        report,
        encoding="utf-8"
    )

    temp_path.replace(output_path)

    return output_path