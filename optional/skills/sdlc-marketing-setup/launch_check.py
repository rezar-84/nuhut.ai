#!/usr/bin/env python3
"""Check that a filled marketing-setup.md is complete enough to launch, or to start ads.

Usage: python3 launch_check.py [path/to/marketing-setup.md]

Exit 0: complete. Exit 1: something is missing, listed one per line. Exit 2: no such file.
It proves that the record is complete and consistent, not that it is true.
Standard library only, Python 3.8+.
"""

import datetime
import math
import re
import sys

DEFAULT_PATH = "{{DOCS_DIR}}/project/marketing-setup.md"
MAX_AGE_DAYS = 7          # an older arrival test proves nothing about today's tags
MIN_EVENTS = 10           # catches a system that loses half its events, not a few percent
DAYS_PER_MONTH = 30.4     # what ad platforms use to turn a daily budget into a month
# Items in the template's two checklists, so deleting an item does not pass it.
READY_ITEMS = 7
ADS_ITEMS = 10


def sections(text):
    """{lower-case '## ' heading: lines}, without comments and fenced blocks."""
    text = re.sub(r"<!--.*?-->", "", text, flags=re.S)
    out, name, fenced = {}, "", False
    for line in text.splitlines():
        if line.lstrip().startswith("```"):
            fenced = not fenced
            continue
        if fenced:
            continue
        if line.startswith("## "):
            name = line[3:].strip().lower()
        out.setdefault(name, []).append(line)
    return out


def clean(cell):
    """A cell's value. The template's _(hints)_ count as blank."""
    return re.sub(r"_\(.*?\)_", "", cell).replace("\\|", "|").strip().strip("`").strip()


def tables(lines):
    """Every table in a section: (header cells, [row cells]), blank rows left out."""
    out, block = [], []
    for line in list(lines) + [""]:
        if line.lstrip().startswith("|"):
            block.append([clean(c) for c in re.split(r"(?<!\\)\|", line.strip())[1:-1]])
            continue
        if len(block) >= 2:
            out.append((block[0], [row for row in block[2:] if any(row)]))
        block = []
    return out


def table_with(lines, first):
    for header, rows in tables(lines):
        if header and header[0].lower() == first:
            return header, rows
    return [], []


def fields(lines):
    return dict((row[0].lower(), row[1]) for row in table_with(lines, "field")[1] if len(row) > 1)


def as_date(value):
    try:
        return datetime.datetime.strptime(value, "%Y-%m-%d").date()
    except ValueError:
        return None


def as_money(value):
    """A positive plain number, else None: '1.500' and '1,500' mean different things to
    different people, so neither is guessed at."""
    if not re.match(r"^[0-9]+(\.[0-9]{1,2})?$", value):
        return None
    return float(value) or None


def check_list(doc, title, expected, problems):
    items = [m for m in (re.match(r"\s*[-*] \[(.)\]\s*(.*)", line)
                         for line in doc.get(title.lower(), [])) if m]
    for m in items:
        if m.group(1).lower() != "x":
            problems.append("%s: not ticked: %s" % (title, m.group(2)))
    if len(items) < expected:
        problems.append("%s: %d of %d checklist items are there; tick an item that does not "
                        "apply and say why, do not delete it" % (title, len(items), expected))


def check_arrival(doc, ads, one_system_reason, today, problems):
    lines = doc.get("arrival test", [])
    facts = fields(lines)
    raw = facts.get("date", "")
    when = as_date(raw)
    if not raw:
        problems.append("Arrival test: no date, so no test is on record")
    elif when is None:
        problems.append("Arrival test: %r is not a YYYY-MM-DD date" % raw)
    elif when > today:
        problems.append("Arrival test: dated %s, in the future" % raw)
    elif (today - when).days > MAX_AGE_DAYS:
        problems.append("Arrival test: %d days old; repeat it (at most %d days)"
                        % ((today - when).days, MAX_AGE_DAYS))
    if facts.get("method", "").lower() != "real device":
        problems.append("Arrival test: the method must be 'real device', not %r; an intercepted "
                        "or simulated request does not show that events arrive"
                        % facts.get("method", ""))
    if not facts.get("device"):
        problems.append("Arrival test: no device named")
    if facts.get("excluded as internal traffic", "").lower() != "no":
        problems.append("Arrival test: 'Excluded as internal traffic' must be no")

    header, rows = table_with(lines, "action")
    systems = header[2:]
    if not systems or not rows:
        problems.append("Arrival test: no counts per action and system")
        return
    if ads and len(systems) < 2 and not one_system_reason:
        problems.append("Arrival test: one analytics system on a site that runs ads; add a "
                        "second, or record the reason under Basics")
    total = 0
    for row in rows:
        if len(row) != len(header) or not row[0] or not re.match(r"^[0-9]+$", row[1]):
            problems.append("Arrival test: cannot read the row %r; it needs an action, the "
                            "number sent and a number per system" % " | ".join(row))
            continue
        sent = int(row[1])
        total += sent
        if not sent:
            problems.append("Arrival test: %s was never sent" % row[0])
        for system, found in zip(systems, row[2:]):
            if not re.match(r"^[0-9]+$", found):
                problems.append("Arrival test: %s has no number for %s" % (row[0], system))
            elif int(found) < sent:
                problems.append("Arrival test: %s: %s received %s of %d"
                                % (row[0], system, found, sent))
            elif int(found) > sent:
                problems.append("Arrival test: %s: %s has %s for %d sent; the event may be "
                                "counted twice" % (row[0], system, found, sent))
    if total < MIN_EVENTS:
        problems.append("Arrival test: %d events sent; send at least %d" % (total, MIN_EVENTS))


def check_budgets(doc, problems):
    lines = doc.get("budgets and stop limits", [])
    cap = as_money(fields(lines).get("monthly cap", ""))
    if cap is None:
        problems.append("Budgets: the monthly cap must be a plain number above 0, such as 1500")
    _, rows = table_with(lines, "campaign")
    if not rows:
        problems.append("Budgets: no campaign is listed")
    monthly = 0.0
    for row in rows:
        if len(row) != 5 or not row[0]:
            problems.append("Budgets: cannot read the row %r; write a | inside a name as \\|"
                            % " | ".join(row))
            continue
        name, daily, stop = row[0], as_money(row[1]), as_money(row[4])
        start, end = as_date(row[2]), as_date(row[3])
        endless = row[3].lower() == "none"
        if daily is None or stop is None:
            problems.append("Budgets: %s needs a daily budget and a stop limit, as plain "
                            "numbers above 0" % name)
        if start is None or (end is None and not endless):
            problems.append("Budgets: %s needs a start date and an end date (or none)" % name)
        monthly += daily or 0
        if None in (daily, stop, start):
            continue
        days = int(math.ceil(round(stop / daily, 6)))
        if end is not None and (end - start).days + 1 < days:
            problems.append("Budgets: %s: the stop limit takes %d days to reach, and the campaign "
                            "runs for %d" % (name, days, max(0, (end - start).days + 1)))
    monthly *= DAYS_PER_MONTH
    if cap is not None and round(monthly, 2) > cap:
        problems.append("Budgets: the daily budgets come to %.2f a month, over the cap of %.2f"
                        % (monthly, cap))


def check(text, today):
    """Every problem found, as a list of one-line messages."""
    doc, problems = sections(text), []
    basics = fields(doc.get("basics", []))
    runs_ads = basics.get("runs ads", "").lower()
    if runs_ads not in ("yes", "no"):
        problems.append("Basics: 'Runs ads' must be yes or no")
    ads = runs_ads != "no"
    check_arrival(doc, ads, basics.get("reason for a single analytics system", ""), today, problems)
    check_list(doc, "Ready to launch", READY_ITEMS, problems)
    if ads:
        check_budgets(doc, problems)
        check_list(doc, "Ready for ads", ADS_ITEMS, problems)
    return problems


def main(argv):
    if len(argv) > 1 or argv[:1] in (["-h"], ["--help"]):
        print(__doc__.strip())
        return 0 if argv[:1] in (["-h"], ["--help"]) else 2
    path = argv[0] if argv else DEFAULT_PATH
    try:
        with open(path, encoding="utf-8") as handle:
            text = handle.read()
    except (OSError, UnicodeDecodeError) as error:
        print("launch-check: cannot read %s: %s" % (path, error), file=sys.stderr)
        return 2
    problems = check(text, datetime.date.today())
    for problem in problems:
        print("FAIL  %s" % problem)
    if problems:
        print("launch-check: not ready, %d to fix in %s" % (len(problems), path))
        return 1
    print("launch-check: the record is complete. It does not prove that the record is true.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
