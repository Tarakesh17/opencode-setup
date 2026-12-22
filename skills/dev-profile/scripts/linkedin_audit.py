#!/usr/bin/env python3
"""Audit a pasted LinkedIn profile against the rules in the dev-profile skill.

Input is text, not a URL: LinkedIn has no free profile API, and scraping it
breaks the user agreement. Paste the profile into assets/linkedin-template.txt
and run this on the file.

    python3 linkedin_audit.py profile.txt
    python3 linkedin_audit.py profile.txt --json
    python3 linkedin_audit.py profile.txt --keywords "embedded,firmware,python"

Exit status: 0 = no FAIL, 1 = at least one FAIL.
"""

from __future__ import annotations

import argparse
import json
import re
import sys

LIMITS = {
    "headline": 220,
    "about": 2600,
    "experience": 2000,   # per role
    "education": 1000,
    "skill": 80,
    "skills_max": 100,
    "post": 3000,
}

BANNED = [
    "aspiring", "passionate", "hardworking", "hard-working", "motivated",
    "seeking opportunities", "looking for opportunities", "team player",
    "detail-oriented", "detail oriented", "results-driven", "results driven",
    "go-getter", "self-starter", "think outside the box", "dynamic professional",
    "proven track record", "synergy", "leverage my", "excellent communication skills",
    "responsible for", "worked on", "helped with", "assisted with", "participated in",
]

WEAK_OPENERS = [
    "responsible for", "worked on", "helped", "assisted", "participated",
    "involved in", "tasked with", "duties included",
]

DEFAULT_KEYWORDS = [
    "embedded", "firmware", "esp32", "microcontroller", "tinyml", "iot",
    "python", "c++", "robotics", "pcb", "opencv", "computer vision",
    "signal processing", "rtos", "linux", "git",
]

EMOJI = re.compile("[\U0001F300-\U0001FAFF\u2600-\u27BF\u2B00-\u2BFF]")
LINK = re.compile(r"(https?://\S+|www\.\S+|github\.com/\S+|linkedin\.com/in/\S+)", re.I)
EMAIL = re.compile(r"[\w.+-]+@[\w-]+\.[\w.]+")
HEADING = re.compile(r"^\s*(?:#{1,4}\s*)?([A-Za-z][A-Za-z &/]{1,30}?)\s*:?\s*$")

SECTIONS = {
    "headline": "headline",
    "about": "about",
    "summary": "about",
    "experience": "experience",
    "work experience": "experience",
    "education": "education",
    "skills": "skills",
    "featured": "featured",
    "projects": "projects",
    "certifications": "certifications",
    "licenses & certifications": "certifications",
    "contact": "contact",
}

findings: list[tuple[str, str, str]] = []   # (level, area, message)


def add(level: str, area: str, message: str) -> None:
    findings.append((level, area, message))


def parse(text: str) -> tuple[dict[str, list[str]], bool]:
    sections: dict[str, list[str]] = {}
    current = None
    structured = False
    for raw in text.splitlines():
        line = raw.rstrip()
        m = HEADING.match(line) if len(line) <= 34 and not line.startswith(("-", "•", "*")) else None
        key = SECTIONS.get(m.group(1).strip().lower()) if m else None
        if key:
            current = key
            sections.setdefault(current, [])
            structured = True
            continue
        if current:
            sections[current].append(line)
        else:
            sections.setdefault("preamble", []).append(line)
    return sections, structured


def clean(lines: list[str]) -> str:
    return "\n".join(lines).strip()


def check_headline(text: str, keywords: list[str]) -> None:
    area = "headline"
    if not text:
        add("FAIL", area, "missing — this is the highest-weight search field on the profile")
        return
    n = len(text)
    if n > LIMITS["headline"]:
        add("FAIL", area, f"{n}/{LIMITS['headline']} chars — over the hard limit, it will be cut")
    elif n < 40:
        add("WARN", area, f"{n} chars — too thin to carry keywords; aim for 80–180")
    elif n > 180:
        add("WARN", area, f"{n} chars — fine, but only the first ~65 show in search and comments")
    else:
        add("PASS", area, f"{n}/{LIMITS['headline']} chars")

    head = text[:65].lower()
    if not any(k in head for k in keywords):
        add("FAIL", area, "no target keyword in the first 65 chars — recruiters see that slice first")

    hits = [k for k in keywords if k in text.lower()]
    if len(hits) < 3:
        add("WARN", area, f"only {len(hits)} target keywords ({', '.join(hits) or 'none'}) — want 3–4")
    else:
        add("PASS", area, f"keywords: {', '.join(hits[:6])}")

    low = text.lower()
    for phrase in BANNED:
        if phrase in low:
            add("FAIL", area, f"banned phrase '{phrase}' — costs a search slot and reads as filler")
    if EMOJI.search(text):
        add("FAIL", area, "emoji — breaks keyword matching and clashes with the rest of the profile")


def check_about(text: str) -> None:
    area = "about"
    if not text:
        add("FAIL", area, "missing — second-chance keyword space and the only place to tell the story")
        return
    n = len(text)
    if n > LIMITS["about"]:
        add("FAIL", area, f"{n}/{LIMITS['about']} chars — over the limit")
    elif n < 400:
        add("WARN", area, f"{n} chars — short; 1,200–1,800 uses the space without padding")
    else:
        add("PASS", area, f"{n}/{LIMITS['about']} chars")

    preview = " ".join(text.split())[:300]
    add("INFO", area, f"preview before 'see more': \"{preview}{'…' if len(preview) == 300 else ''}\"")

    if not re.search(r"\d", text):
        add("WARN", area, "no number anywhere — not one claim is measurable")
    if not (LINK.search(text) or EMAIL.search(text)):
        add("WARN", area, "no link or email — the reader has nowhere to go next")

    low = text.lower()
    for phrase in BANNED:
        if phrase in low:
            add("FAIL", area, f"banned phrase '{phrase}'")


def check_experience(lines: list[str]) -> None:
    area = "experience"
    body = [l.strip() for l in lines if l.strip()]
    if not body:
        add("WARN", area, "empty — for a student, Projects plus one real role is enough; leave it blank rather than padded")
        return

    bullets = [l for l in body if l.startswith(("-", "•", "*", "–"))]
    if not bullets:
        add("WARN", area, "no bullets — one paragraph per role gets skipped")
        return

    quantified = [b for b in bullets if re.search(r"\d", b)]
    ratio = len(quantified) / len(bullets)
    if ratio < 0.4:
        add("WARN", area, f"{len(quantified)}/{len(bullets)} bullets contain a number — target 60%+")
    else:
        add("PASS", area, f"{len(quantified)}/{len(bullets)} bullets quantified")

    weak = [b for b in bullets if any(b.lower().lstrip("-•*– ").startswith(w) for w in WEAK_OPENERS)]
    if weak:
        add("FAIL", area, f"{len(weak)} bullet(s) open with 'responsible for / worked on / helped' — start with the verb and the result")
    else:
        add("PASS", area, "no weak bullet openers")

    over = sum(1 for b in bullets if len(b) > 320)
    if over:
        add("WARN", area, f"{over} bullet(s) over 320 chars — split or cut")


def check_skills(text: str) -> None:
    area = "skills"
    if not text:
        add("FAIL", area, "missing — skills are a search filter, not decoration")
        return
    items = [s.strip() for s in re.split(r"[,\n·•|]", text) if s.strip()]
    n = len(items)
    if n > LIMITS["skills_max"]:
        add("FAIL", area, f"{n} skills — hard limit is {LIMITS['skills_max']}")
    elif n < 10:
        add("WARN", area, f"{n} skills — too few to be found; 20–35 relevant is the range")
    elif n > 40:
        add("WARN", area, f"{n} skills — past ~35 nobody reads them and relevance dilutes")
    else:
        add("PASS", area, f"{n} skills")

    long = [s for s in items if len(s) > LIMITS["skill"]]
    if long:
        add("WARN", area, f"{len(long)} skill(s) over {LIMITS['skill']} chars")
    dupes = {s for s in items if items.count(s) > 1}
    if dupes:
        add("WARN", area, f"duplicates: {', '.join(sorted(dupes))}")


def check_featured(lines: list[str]) -> None:
    area = "featured"
    items = [l for l in lines if l.strip()]
    if not items:
        add("WARN", area, "empty — this is the only section that shows work instead of claiming it")
        return
    if len(items) < 3:
        add("WARN", area, f"{len(items)} item(s) — 3–6 curated items is the useful range")
    elif len(items) > 6:
        add("WARN", area, f"{len(items)} items — visitors scan the first three; cut to 6 max")
    else:
        add("PASS", area, f"{len(items)} items")
    # a native video or a résumé lives on LinkedIn itself; only unattached projects need a URL
    need_link = [l for l in items if not re.search(r"(?i)video|resume|cv\b|pdf|photo", l)]
    linked = [l for l in need_link if LINK.search(l)]
    if len(linked) < len(need_link):
        add("WARN", area, f"{len(need_link) - len(linked)} item(s) have no link — an unreachable artifact is a claim")


def check_links(sections: dict[str, list[str]]) -> None:
    area = "links"
    blob = "\n".join("\n".join(v) for v in sections.values())
    if not LINK.search(blob):
        add("FAIL", area, "no URL anywhere — GitHub, demo or email must appear at least once")
    if "github.com/" not in blob.lower():
        add("WARN", area, "no GitHub link — LinkedIn states, GitHub proves")


def verdict() -> str:
    fails = sum(1 for lvl, _, _ in findings if lvl == "FAIL")
    warns = sum(1 for lvl, _, _ in findings if lvl == "WARN")
    if fails:
        return f"FIX FIRST — {fails} blocker(s), {warns} warning(s)"
    if warns:
        return f"CLOSE — {warns} warning(s), no blockers"
    return "READY — no blockers, no warnings"


def main() -> int:
    ap = argparse.ArgumentParser(description="Audit a pasted LinkedIn profile.")
    ap.add_argument("path", help="text file (see assets/linkedin-template.txt)")
    ap.add_argument("--keywords", default=",".join(DEFAULT_KEYWORDS),
                    help="comma-separated target keywords for the role")
    ap.add_argument("--json", action="store_true", help="machine-readable output")
    args = ap.parse_args()

    try:
        text = open(args.path, encoding="utf-8").read()
    except OSError as e:
        print(f"cannot read {args.path}: {e}", file=sys.stderr)
        return 2

    keywords = [k.strip().lower() for k in args.keywords.split(",") if k.strip()]
    sections, structured = parse(text)

    if not structured:
        add("WARN", "input", "no section markers found — treating the first line as the headline")
        lines = [l for l in text.splitlines() if l.strip()]
        sections = {"headline": lines[:1], "about": lines[1:]}

    check_headline(clean(sections.get("headline", [])), keywords)
    check_about(clean(sections.get("about", [])))
    check_experience(sections.get("experience", []))
    check_skills(clean(sections.get("skills", [])))
    check_featured(sections.get("featured", []))
    check_links(sections)

    if args.json:
        print(json.dumps({"verdict": verdict(),
                          "findings": [{"level": l, "area": a, "message": m} for l, a, m in findings]},
                         indent=2))
    else:
        order = ["FAIL", "WARN", "INFO", "PASS"]
        rank = {k: i for i, k in enumerate(order)}
        for level, area, message in sorted(findings, key=lambda f: (rank[f[0]], f[1])):
            print(f"[{level}] {area}: {message}")
        fails = sum(1 for l, _, _ in findings if l == "FAIL")
        warns = sum(1 for l, _, _ in findings if l == "WARN")
        print(f"\n{verdict()}")
        print(f"{fails} FAIL · {warns} WARN · {len(findings)} checks")

    return 1 if any(l == "FAIL" for l, _, _ in findings) else 0


if __name__ == "__main__":
    sys.exit(main())
