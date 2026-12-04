#!/usr/bin/env python3

import sys
from datetime import date, timedelta


def format_days(days, faded_alpha):
    lines = []
    for index, day in enumerate(days):
        text = f"|\u2009{day.strftime('%a %d')}"
        if index in faded_alpha:
            text = f'<span alpha="{faded_alpha[index]}">{text}</span>'
        lines.append(text)
    return "\n".join(lines)


def calendar_text(view):
    today = date.today()
    if view == "previous":
        days = (today - timedelta(days=offset) for offset in range(5, 0, -1))
        return format_days(days, {0: "35%", 1: "45%"})
    if view == "day":
        return str(today.day)
    if view == "month":
        return today.strftime("%A\n%B")
    if view == "next":
        days = (today + timedelta(days=offset) for offset in range(1, 6))
        return format_days(days, {3: "45%", 4: "35%"})
    raise SystemExit("Usage: calendar_data.py {previous|day|month|next}")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("Usage: calendar_data.py {previous|day|month|next}")
    print(calendar_text(sys.argv[1]))
