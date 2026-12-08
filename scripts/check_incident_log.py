#!/usr/bin/env python3
"""Validate an incident log written in markdown.

Usage:
    python -I check_incident_log.py incident.md

Layout is in references/log-template.md. Sections are matched by keyword in
their heading: declaration, roles, timeline, status update, mitigation, root
cause, decision, close criteria, handoff.

Checks: severity and start time, impact with a number, cadence against the
severity table, three roles, timeline order and count, evidence on every claim
line, status update gaps against the cadence, mitigation before root cause,
numbered decisions with reasons, close checkboxes, handoff after four hours,
closing time, the final status line and whether it matches the checkboxes,
vague or blame phrases, placeholders.

Exit code is always 0. The report prints OK, WARN and FAIL lines and a score.
Score: OK counts 1, WARN counts 0.5, FAIL counts 0, divided by all checks.
"""
import argparse
import re

HEADING_RE = re.compile(r"^(#{1,6})\s+(.*\S)\s*$")
TIMELINE_RE = re.compile(r"^\s*[-*]\s+(\d{2}):(\d{2})\s*UTC\s*:", re.I)
SEVERITY_RE = re.compile(r"(?i)severity\s*:\s*\**\s*(SEV[1-4])\b")
START_RE = re.compile(r"(?i)\bstart\s*:\s*\**\s*(\d{2}):(\d{2})\s*UTC")
CLOSED_RE = re.compile(r"(?i)closed\s*:\s*\**\s*(\d{2}):(\d{2})\s*UTC")
CADENCE_RE = re.compile(r"(?i)cadence\s*:\s*\**\s*(\d+)\s*min")
STATUS_LINE_RE = re.compile(r"^Status:\s*(DONE|DONE_WITH_CONCERNS|BLOCKED)\s*$")
CHECKBOX_RE = re.compile(r"^\s*[-*]\s+\[( |x|X)\]")
DECISION_RE = re.compile(r"^\s*(?:[-*]\s+)?\**D(\d+)\b")
CLAIM_RE = re.compile(r"(?i)\b(confirmed|shows?|returns?|reduced|back to|recovered|rolled back|rollback|set to|changed|deployed|restored)\b")
MITIGATION_RE = re.compile(r"(?i)mitigat|rolled back|roll back|rollback|\bflag\b|failover|fail over|shed|turned off|set to off|disabled")
CAUSE_CONFIRMED_RE = re.compile(r"(?i)cause.*confirmed|confirmed.*cause")
VAGUE = ["seems better", "probably", "should be fine", "i think it is fixed", "looks fixed", "fixed it"]
BLAME_RE = re.compile(r"(?i)human error|careless|their fault|broke it|forgot to")
PLACEHOLDER_RE = re.compile(r"(?i)\b(tbd|todo|xxx|lorem)\b")
CADENCE = {1: 30, 2: 60, 3: 240, 4: 1440}


class Report:
    def __init__(self):
        self.rows = []

    def add(self, status, msg):
        self.rows.append((status, msg))

    def score(self):
        if not self.rows:
            return 0
        ok = sum(1 for s, _ in self.rows if s == "OK")
        warn = sum(1 for s, _ in self.rows if s == "WARN")
        return round(100 * (ok + 0.5 * warn) / len(self.rows))


def parse_sections(lines):
    sections = []
    current = {"title": "(preamble)", "body": []}
    for line in lines:
        m = HEADING_RE.match(line)
        if m:
            sections.append(current)
            current = {"title": m.group(2).lower(), "body": []}
        else:
            current["body"].append(line)
    sections.append(current)
    return sections


def find(sections, keyword):
    return [l for s in sections if keyword in s["title"] for l in s["body"]]


def minutes(h, m):
    return int(h) * 60 + int(m)


def need_section(sections, r, label, keyword, level):
    body = find(sections, keyword)
    present = any(keyword in s["title"] for s in sections)
    if present:
        r.add("OK", f"{label} section present")
    else:
        r.add(level, f"{label} section missing")
    return body


def check_title(lines, r):
    if any((m := HEADING_RE.match(l)) and len(m.group(1)) == 1 for l in lines):
        r.add("OK", "title present (level 1 heading)")
    else:
        r.add("WARN", "no level 1 title heading")


def check_declaration(sections, r):
    body = need_section(sections, r, "declaration", "declaration", "FAIL")
    text = "\n".join(body)
    sev = SEVERITY_RE.search(text)
    if not sev:
        r.add("FAIL", "declaration has no Severity (SEV1 to SEV4)")
        sev_num = None
    else:
        r.add("OK", f"severity declared as {sev.group(1).upper()}")
        sev_num = int(sev.group(1)[-1])
    if START_RE.search(text):
        r.add("OK", "declaration has a start time in UTC")
    else:
        r.add("FAIL", "declaration has no 'Start: HH:MM UTC'")
    impact = [l for l in body if re.search(r"(?i)impact\s*:", l)]
    if impact and re.search(r"\d", impact[0]):
        r.add("OK", "impact is stated with a number")
    else:
        r.add("WARN", "impact has no number; give users, error rate or region size")
    cad = CADENCE_RE.search(text)
    if not cad:
        r.add("WARN", "declaration has no 'Cadence: N min'")
        return sev_num, None
    cadence = int(cad.group(1))
    if sev_num and cadence > CADENCE[sev_num]:
        r.add("WARN", f"cadence {cadence} min is longer than {CADENCE[sev_num]} min for SEV{sev_num}")
    else:
        r.add("OK", f"cadence {cadence} min fits the severity table")
    if not re.search(r"(?i)declared by", text):
        r.add("WARN", "declaration does not say who declared the incident")
    return sev_num, cadence


def check_roles(sections, r):
    body = need_section(sections, r, "roles", "roles", "FAIL")
    text = "\n".join(body).lower()
    for role in ("commander", "ops", "comms"):
        if role in text:
            r.add("OK", f"role present: {role}")
        else:
            r.add("FAIL", f"role missing: {role}")


def timeline_entries(lines):
    out = []
    for l in lines:
        m = TIMELINE_RE.match(l)
        if m:
            out.append((minutes(m.group(1), m.group(2)), l))
    return out


def check_timeline(sections, r):
    body = need_section(sections, r, "timeline", "timeline", "FAIL")
    entries = timeline_entries(body)
    if len(entries) < 3:
        r.add("FAIL", f"timeline has {len(entries)} timed entries; log at least three")
    else:
        r.add("OK", f"timeline has {len(entries)} timed entries")
    times = [t for t, _ in entries]
    if times != sorted(times):
        r.add("FAIL", "timeline entries are out of time order")
    else:
        r.add("OK", "timeline entries are in time order")
    claims = [l for _, l in entries if CLAIM_RE.search(l) and "evidence" not in l.lower() and "`" not in l]
    if claims:
        r.add("FAIL", f"{len(claims)} timeline claim(s) have no evidence (command and output)")
    else:
        r.add("OK", "every timeline claim has evidence")
    bare = [l for _, l in entries if re.search(r"(?i)\bcause\b", l) and not re.search(r"(?i)hypothes|confirmed", l)]
    if bare:
        r.add("WARN", f"{len(bare)} cause statement(s) without a Hypothesis or Confirmed label")
    else:
        r.add("OK", "cause statements are labelled")
    return entries


def check_status_updates(sections, r, cadence):
    body = find(sections, "status update")
    if not any("status update" in s["title"] for s in sections):
        r.add("WARN", "status updates section missing")
        return
    entries = [minutes(m.group(1), m.group(2)) for l in body for m in [TIMELINE_RE.match(l)] if m]
    if not entries:
        r.add("WARN", "status updates section has no timed entries")
        return
    r.add("OK", f"{len(entries)} status update(s) logged")
    if cadence is None:
        return
    gaps = [b - a for a, b in zip(entries, entries[1:])]
    worst = max(gaps) if gaps else 0
    if worst > 2 * cadence:
        r.add("FAIL", f"status gap of {worst} min is more than twice the {cadence} min cadence")
    elif worst > cadence:
        r.add("WARN", f"status gap of {worst} min is longer than the {cadence} min cadence")
    else:
        r.add("OK", f"status updates stay within the {cadence} min cadence")


def check_mitigation(sections, r, entries, sev_num):
    need_section(sections, r, "mitigation", "mitigation", "WARN" if sev_num in (None, 3, 4) else "FAIL")
    mit_times = [t for t, l in entries if MITIGATION_RE.search(l)]
    cause_times = [t for t, l in entries if CAUSE_CONFIRMED_RE.search(l)]
    if not mit_times:
        r.add("WARN", "timeline records no mitigation action")
    elif cause_times and min(cause_times) < min(mit_times):
        r.add("WARN", "root cause confirmed before mitigation; check that impact was not left running")
    else:
        r.add("OK", "mitigation recorded before or without a confirmed root cause")


def check_root_cause(sections, r):
    body = need_section(sections, r, "root cause", "root cause", "WARN")
    text = "\n".join(body)
    if re.search(r"(?i)hypothesis|confirmed", text):
        r.add("OK", "root cause is labelled hypothesis or confirmed")
    elif body:
        r.add("WARN", "root cause is not labelled hypothesis or confirmed")


def check_decisions(sections, r):
    body = need_section(sections, r, "decision log", "decision", "FAIL")
    if not body:
        return
    items, current = [], None
    for line in body:
        m = DECISION_RE.match(line)
        if m:
            current = [int(m.group(1)), [line]]
            items.append(current)
        elif current is not None:
            current[1].append(line)
    if not items:
        r.add("FAIL", "decision log has no D1, D2 entries")
        return
    numbers = [n for n, _ in items]
    if numbers != list(range(1, len(numbers) + 1)):
        r.add("FAIL", f"decision numbers are not D1..D{len(numbers)} in order: {numbers}")
    else:
        r.add("OK", f"{len(numbers)} decisions numbered in order")
    no_reason = [n for n, lines in items if not re.search(r"(?i)reason", "\n".join(lines))]
    if no_reason:
        r.add("WARN", f"decision(s) {no_reason} have no reason")
    else:
        r.add("OK", "every decision has a reason")


def check_close(sections, r, status):
    body = need_section(sections, r, "close criteria", "close", "FAIL")
    boxes = [l for l in body if CHECKBOX_RE.match(l)]
    if not boxes:
        r.add("FAIL", "close criteria has no checkboxes")
        return None
    open_items = [l for l in boxes if not re.match(r"^\s*[-*]\s+\[(x|X)\]", l)]
    r.add("OK", f"{len(boxes)} close criteria, {len(open_items)} open")
    if status == "DONE" and open_items:
        r.add("FAIL", "status is DONE but close criteria are still open")
    return open_items


def check_handoff(sections, r, duration):
    has = any("handoff" in s["title"] for s in sections)
    if duration is not None and duration > 240 and not has:
        r.add("WARN", f"incident ran {duration} min with no handoff section")
    elif has:
        text = "\n".join(find(sections, "handoff")).lower()
        if "outgoing" in text and "incoming" in text:
            r.add("OK", "handoff names outgoing and incoming commanders")
        else:
            r.add("WARN", "handoff does not name outgoing and incoming commanders")
    else:
        r.add("OK", "no handoff needed (under four hours)")


def check_status_line(lines, r):
    tail = [l.strip() for l in lines if l.strip()]
    last = tail[-1] if tail else ""
    m = STATUS_LINE_RE.match(last)
    if not m:
        r.add("FAIL", "last line is not 'Status: DONE', 'Status: DONE_WITH_CONCERNS' or 'Status: BLOCKED'")
        return None
    r.add("OK", f"final status is {m.group(1)}")
    return m.group(1)


def check_phrases(lines, r):
    text = "\n".join(lines).lower()
    vague = [p for p in VAGUE if p in text]
    if vague:
        r.add("WARN", f"vague phrase(s) {vague}; state the measured value and the time")
    else:
        r.add("OK", "no vague phrases")
    if BLAME_RE.search("\n".join(lines)):
        r.add("WARN", "blame language found; describe the system condition instead")
    else:
        r.add("OK", "no blame language")
    hits = [i for i, l in enumerate(lines, 1) if PLACEHOLDER_RE.search(l)]
    if hits:
        r.add("WARN", f"{len(hits)} placeholder line(s) (TBD, TODO, XXX)")
    else:
        r.add("OK", "no placeholders left")


def lint(text, r):
    lines = text.splitlines()
    sections = parse_sections(lines)
    check_title(lines, r)
    sev_num, cadence = check_declaration(sections, r)
    check_roles(sections, r)
    entries = check_timeline(sections, r)
    check_status_updates(sections, r, cadence)
    check_mitigation(sections, r, entries, sev_num)
    check_root_cause(sections, r)
    check_decisions(sections, r)
    status = check_status_line(lines, r)
    check_close(sections, r, status)
    closed = CLOSED_RE.search(text)
    start = START_RE.search(text)
    duration = None
    if closed and start:
        duration = minutes(closed.group(1), closed.group(2)) - minutes(start.group(1), start.group(2))
    if status == "DONE" and not closed:
        r.add("FAIL", "status is DONE but no 'Closed: HH:MM UTC' line")
    check_handoff(sections, r, duration)
    if status == "DONE_WITH_CONCERNS" and not re.search(r"(?i)follow-?up|concern", text):
        r.add("WARN", "DONE_WITH_CONCERNS but no follow-up or concern is named")
    check_phrases(lines, r)


def main():
    parser = argparse.ArgumentParser(description="Validate an incident log (.md).")
    parser.add_argument("path", help="incident log markdown file")
    args = parser.parse_args()
    r = Report()
    try:
        with open(args.path, encoding="utf-8") as fh:
            lint(fh.read(), r)
    except OSError as exc:
        r.add("FAIL", f"could not read incident log: {exc}")
    for status, msg in r.rows:
        print(f"{status:<5} {msg}")
    ok = sum(1 for s, _ in r.rows if s == "OK")
    warn = sum(1 for s, _ in r.rows if s == "WARN")
    fail = sum(1 for s, _ in r.rows if s == "FAIL")
    print(f"\nScore: {r.score()}/100  (OK {ok}, WARN {warn}, FAIL {fail})")


if __name__ == "__main__":
    main()
