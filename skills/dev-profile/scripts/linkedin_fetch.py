#!/usr/bin/env python3
"""Read your own LinkedIn profile through the Firefox login and dump it as text.

LinkedIn has no free profile API, and the logged-out page is an auth wall. This
copies the Firefox cookies (LinkedIn hosts only) into a throw-away profile, opens
the profile and its detail pages in headless Firefox, scrolls until the lazy
sections render, and writes the text a visitor sees. Nothing is liked, followed,
posted or saved server-side; the temporary profile is deleted on exit.

    python3 linkedin_fetch.py https://www.linkedin.com/in/<you>/ > profile.txt
    python3 linkedin_fetch.py --url ... --raw        # unparsed profile innerText
    python3 linkedin_fetch.py --url ... --out profile.txt

Then audit it:

    python3 linkedin_audit.py profile.txt

Requires the `websockets` package (already in ~/.venvs/japedit).
"""

from __future__ import annotations

import argparse
import asyncio
import json
import random
import re
import shutil
import socket
import sqlite3
import subprocess
import sys
import tempfile
from pathlib import Path

FIREFOX = "/Applications/Firefox.app/Contents/MacOS/firefox"
FF_ROOT = Path.home() / "Library/Application Support/Firefox/Profiles"
BAD_PATHS = ("/login", "/authwall", "/checkpoint", "/uas/login", "/signup")
DETAILS = ("experience", "education", "skills", "projects")

PREFS = """
user_pref("browser.shell.checkDefaultBrowser", false);
user_pref("browser.startup.homepage_override.mstone", "ignore");
user_pref("browser.aboutwelcome.enabled", false);
user_pref("datareporting.policy.dataSubmissionEnabled", false);
user_pref("toolkit.telemetry.reportingpolicy.firstRun", false);
user_pref("browser.sessionstore.resume_from_crash", false);
user_pref("app.update.disabledForTesting", true);
user_pref("media.autoplay.default", 5);
user_pref("media.autoplay.blocking_policy", 2);
"""

HEADINGS = [
    "About", "Experience", "Education", "Licenses & certifications", "Projects",
    "Skills", "Featured", "Recommendations", "Honors & awards", "Publications",
    "Volunteering", "Languages", "Organizations",
]
STOP = [
    "People also viewed", "People you may know", "Explore premium profiles",
    "You might like", "Promoted", "More profiles for you", "Activity",
]
NOISE = {
    "Edit", "Add section", "Show all", "Show less", "Show more", "…see more",
    "see more", "Follow", "Connect", "Message", "More", "Pending", "·", "•",
    "Add profile section", "Enhance profile", "Open to work", "Open to",
    "Show credential", "Show all activity", "Save", "Share profile", "View",
    "Page 1 of 1", "Next", "Previous",
}
NOISE_PREFIX = ("Skip to", "0 notifications", "Try Premium", "Private to you")
CUT = {"Profile language", "Who your viewers also viewed", "People also viewed",
       "People you may know", "Select language", "Questions?"}
SKILL_CHROME = {"All", "Industry Knowledge", "Tools & Technologies", "Other Skills",
                "Business Knowledge", "Interpersonal Skills"}


class Browser:
    async def start(self, profile_dir: Path) -> None:
        self.dir = Path(tempfile.mkdtemp(prefix="liff."))
        for suf in ("", "-wal", "-shm"):
            src = profile_dir / f"cookies.sqlite{suf}"
            if src.exists():
                shutil.copy2(src, self.dir / f"cookies.sqlite{suf}")
        con = sqlite3.connect(self.dir / "cookies.sqlite")
        con.execute("delete from moz_cookies where host not like '%linkedin.com'")
        con.commit()
        con.execute("pragma wal_checkpoint(truncate)")
        con.execute("vacuum")
        con.close()
        (self.dir / "user.js").write_text(PREFS)

        s = socket.socket()
        s.bind(("127.0.0.1", 0))
        self.port = s.getsockname()[1]
        s.close()
        self.proc = subprocess.Popen(
            [FIREFOX, "--headless", "--no-remote", "--profile", str(self.dir),
             f"--remote-debugging-port={self.port}", "--window-size", "1280,2400"],
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

        import websockets
        self.ws = None
        for _ in range(360):
            try:
                self.ws = await websockets.connect(
                    f"ws://127.0.0.1:{self.port}/session", max_size=None,
                    ping_interval=None, open_timeout=5)
                break
            except Exception:
                if self.proc.poll() is not None:
                    break
                await asyncio.sleep(0.5)
        if self.ws is None:
            self.close()
            raise RuntimeError("headless Firefox did not start")
        self.n = 0
        await self.cmd("session.new", {"capabilities": {}})
        tree = await self.cmd("browsingContext.getTree", {"maxDepth": 0})
        self.ctx = tree["contexts"][0]["context"]

    async def cmd(self, method: str, params=None, timeout=120):
        self.n += 1
        mid = self.n
        await self.ws.send(json.dumps({"id": mid, "method": method, "params": params or {}}))

        async def wait():
            while True:
                m = json.loads(await self.ws.recv())
                if m.get("id") == mid:
                    if m.get("type") == "error":
                        raise RuntimeError(f"{method}: {m.get('error')}: {m.get('message')}")
                    return m.get("result")

        return await asyncio.wait_for(wait(), timeout)

    async def js(self, expr: str):
        r = await self.cmd("script.evaluate", {
            "expression": expr, "target": {"context": self.ctx},
            "awaitPromise": True, "resultOwnership": "none"})
        if r.get("type") == "exception":
            raise RuntimeError(r["exceptionDetails"].get("text"))
        return r["result"].get("value")

    async def goto(self, url: str) -> str:
        await self.cmd("browsingContext.navigate",
                       {"context": self.ctx, "url": url, "wait": "complete"}, 180)
        await asyncio.sleep(random.uniform(2.5, 4.0))
        await self.js("""(async () => {
            for (let i = 0; i < 4; i++) {
                window.scrollTo(0, document.body.scrollHeight);
                await new Promise(r => setTimeout(r, 700));
            }
            window.scrollTo(0, 0);
            await new Promise(r => setTimeout(r, 400));
            return true;
        })()""")
        return await self.js("location.pathname + location.search")

    async def text(self) -> str:
        return await self.js(
            "(() => { const m = document.querySelector('main') || "
            "document.querySelector('#workspace'); "
            "return (m || document.body).innerText; })()") or ""

    async def exit_code(self) -> None:
        try:
            await self.cmd("session.end", timeout=10)
        except Exception:
            pass
        self.close()

    def close(self) -> None:
        try:
            self.proc.terminate()
            self.proc.wait(10)
        except Exception:
            try:
                self.proc.kill()
            except Exception:
                pass
        shutil.rmtree(self.dir, ignore_errors=True)


def find_profile() -> Path:
    candidates = [p for p in FF_ROOT.glob("*.default*") if (p / "cookies.sqlite").exists()]
    if not candidates:
        raise SystemExit("no Firefox profile with cookies.sqlite found")
    return max(candidates, key=lambda p: (p / "cookies.sqlite").stat().st_mtime)


def clean_lines(text: str) -> list[str]:
    out = []
    for l in text.splitlines():
        l = l.strip()
        if not l or l in NOISE or l.startswith(NOISE_PREFIX):
            continue
        out.append(l)
    return out


def between(lines: list[str], start: str, end: set[str]) -> list[str]:
    try:
        i = lines.index(start) + 1
    except ValueError:
        return []
    out = []
    for l in lines[i:]:
        if l in end:
            break
        out.append(l)
    return out


def split_profile(text: str) -> dict[str, list[str]]:
    lines = clean_lines(text)
    for i, l in enumerate(lines):
        if l in STOP:
            lines = lines[:i]
            break

    name = lines[0] if lines else ""
    headline = next((l for l in lines[1:6] if l and l != name), "")
    end = set(HEADINGS) | {"Top skills", "Analytics", "Suggested for you", "Activity"}

    about = between(lines, "About", end)
    featured = between(lines, "Featured", end)
    top = between(lines, "Top skills", end)

    # drop the trailing "… more" and the metric chrome around the top card
    about = [l for l in about if not re.fullmatch(r"[\d,.]+ (profile views|search appearances|post impressions)", l)]
    about = [l for l in about if l not in {"… more", "see more", "…more"}]
    featured = [l for l in featured if l.lower() not in {"media", "click to view/download the full pdf document."}]

    return {"name": [name], "headline": [headline], "about": about,
            "featured": featured, "top_skills": top}


def trim_tail(lines: list[str]) -> list[str]:
    out = []
    for l in lines:
        if l in CUT or l.startswith("LinkedIn Corporation"):
            break
        out.append(l)
    return out


def clean_skills(lines: list[str]) -> list[str]:
    """Drop filter chips and the 'where used' context that follows each skill."""
    out = []
    for l in lines:
        if l in SKILL_CHROME or len(l) > 70:
            continue
        if "Course" in l or " at " in l or l.endswith("Institute of Technology"):
            continue
        out.append(l)
    return list(dict.fromkeys(out))


def split_details(text: str, section: str) -> list[str]:
    lines = clean_lines(text)
    try:
        i = lines.index(section) + 1
    except ValueError:
        return []
    return trim_tail(lines[i:])


def as_template(profile: dict[str, list[str]], details: dict[str, list[str]]) -> str:
    def line(key: str) -> str:
        return " ".join(profile.get(key, [])).strip()

    skills = clean_skills(details.get("skills", [])) or [
        s for l in profile.get("top_skills", [])
        for s in re.split(r"\s*•\s*", l) if s.strip()]
    exp = details.get("experience", [])
    featured = profile.get("featured", [])

    return "\n\n".join([
        f"# NAME\n{line('name')}",
        f"# HEADLINE\n{line('headline')}",
        f"# ABOUT\n" + "\n".join(profile.get("about", [])),
        "# EXPERIENCE\n" + "\n".join(exp),
        "# SKILLS\n" + ", ".join(dict.fromkeys(skills)),
        "# FEATURED\n" + "\n".join(featured),
    ]) + "\n"


async def run(url: str, profile_dir: Path) -> tuple[dict[str, list[str]], dict[str, list[str]], str]:
    base = url.rstrip("/")
    b = Browser()
    await b.start(profile_dir)
    try:
        path = await b.goto(base + "/")
        if any(path.startswith(p) for p in BAD_PATHS):
            raise SystemExit(f"redirected to {path} — the Firefox session is not logged in")
        raw = await b.text()
        if len(raw) < 500:
            raise SystemExit("page returned almost no text — likely an auth wall")
        profile = split_profile(raw)

        details: dict[str, list[str]] = {}
        for section in DETAILS:
            await b.goto(f"{base}/details/{section}/")
            details[section] = split_details(await b.text(), section.title() if section != "skills" else "Skills")
        return profile, details, raw
    finally:
        await b.exit_code()


def main() -> int:
    ap = argparse.ArgumentParser(description="Dump your own LinkedIn profile as text.")
    ap.add_argument("url", nargs="?", help="profile URL")
    ap.add_argument("--url", dest="url_opt", help="profile URL")
    ap.add_argument("--profile", help="Firefox profile directory (default: most recent)")
    ap.add_argument("--raw", action="store_true", help="print unparsed profile innerText")
    ap.add_argument("--out", help="write to this file instead of stdout")
    args = ap.parse_args()

    url = args.url or args.url_opt
    if not url:
        ap.error("pass the profile URL")
    if not url.startswith("http"):
        url = "https://www.linkedin.com/in/" + url.strip("/") + "/"

    profile_dir = Path(args.profile).expanduser() if args.profile else find_profile()
    profile, details, raw = asyncio.run(run(url, profile_dir))
    out = raw if args.raw else as_template(profile, details)

    if args.out:
        Path(args.out).write_text(out, encoding="utf-8")
        print(f"wrote {args.out} ({len(out)} chars)")
    else:
        sys.stdout.write(out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
