#!/usr/bin/env python3
"""Facts gate: check the site's text against the CV never-claim rules.

Usage: python3 scripts/facts_gate.py [index.html] [--pdf public/Lioz-Akirav-CV.pdf] [--job-search ~/Documents/projects/job-search]

Checks visible text, meta/alt/title/aria-label attributes and JSON-LD (HTML comments are ignored):
  1. every forbidden_phrases / warn_phrases entry in <job-search>/config/cv-facts.json
     (case-insensitive substring, same as career-ops' gate)
  2. site-specific rules: React, AWS and Next.js may appear only in their allowed context,
     no em dashes, no stock verbs, no Hebrew characters, no budget-survey or live-survey links.
  3. the downloadable CV PDF holds no phone number (text, link targets, metadata). The number itself is
     read from <job-search>/cv.md and never written here or printed: this repo is published.
     A missing PDF, or missing poppler tools (pdftotext, pdfinfo), fails too.
Exit 0 = pass, 1 = forbidden hit, 2 = usage error.
"""
import argparse, html, json, os, re, subprocess, sys

ap = argparse.ArgumentParser()
ap.add_argument("page", nargs="?", default="index.html")
ap.add_argument("--pdf", default="public/Lioz-Akirav-CV.pdf")
ap.add_argument("--job-search", default=os.path.expanduser("~/Documents/projects/job-search"))
args = ap.parse_args()

cfg_path = os.path.join(args.job_search, "config", "cv-facts.json")
if not os.path.exists(cfg_path) or not os.path.exists(args.page):
    print(f"usage error: need {args.page} and {cfg_path}")
    sys.exit(2)
cfg = json.load(open(cfg_path, encoding="utf-8"))
src = open(args.page, encoding="utf-8").read()
raw_href = re.findall(r'href="([^"]+)"', re.sub(r"<!--.*?-->", "", src, flags=re.S))

nocom = re.sub(r"<!--.*?-->", "", src, flags=re.S)
attrs = " ".join(re.findall(r'(?:content|alt|title|aria-label)="([^"]*)"', nocom))
ld = " ".join(re.findall(r'<script type="application/ld\+json">(.*?)</script>', nocom, flags=re.S))
body = re.sub(r"<script.*?</script>|<style.*?</style>", "", nocom, flags=re.S)
body = re.sub(r"<[^>]+>", ". ", body)
text = re.sub(r"\s+", " ", html.unescape(" ".join([body, attrs, ld]))).lower()

fail = False
for key, fatal in (("forbidden_phrases", True), ("warn_phrases", False)):
    hits = [p for p in cfg.get(key, []) if p.lower() in text]
    print(f"{key}: {len(cfg.get(key, []))} checked, hits: {hits or 'none'}")
    fail |= fatal and bool(hits)

# term -> substring that must appear within ~200 chars before it (its only allowed context)
allowed = {r"\breact\b": "voting system", r"\baws\b": "", r"next\.js": "per-ip rate limiting"}
for pat, ctx in allowed.items():
    for m in re.finditer(pat, text):
        window = text[max(0, m.start() - 200): m.end() + 60]
        # the row label has to say "course", since the text itself no longer does
        ok = bool(re.search(r"\bcourse[. ]+aws cloud practitioner essentials \(dec 2023\)", window)) if pat == r"\baws\b" else (ctx in window)
        if not ok:
            print(f"FAIL {pat} outside its allowed context: ...{window}...")
            fail = True

for pat, label in [("—", "em dash"), (r"spearheaded|leveraged|orchestrated|honed|streamlined", "stock verb"),
                   (r"[֐-׿]", "Hebrew character"), (r"\bpresent\b(?!ed)", "'present' (open end date?)")]:
    for m in re.finditer(pat, text):
        print(f"FAIL {label}: ...{text[max(0, m.start() - 60): m.end() + 40]}...")
        fail = True

for h in raw_href:
    if re.search(r"budget-survey|survey\.csariel", h):
        print(f"FAIL blocked link (never-claim): {h}")
        fail = True

# --- the CV PDF is public: no phone number in it
SEP = r"[\s().\-\u2010-\u2015\u2212/]*"  # what people write between digits
PHONE = re.compile(rf"(?<![\w.])(?:\+{SEP}(?:\d{SEP}){{8,14}}|0{SEP}(?:[23489]|[57]\d){SEP}(?:\d{SEP}){{6}}\d(?!\d))|\btel:", re.I)


def pdf_phone_problem(pdf, cv_md):
    """Return why the PDF fails, or None. Never returns the number."""
    if not os.path.exists(pdf):
        return f"{pdf} is missing"
    m = re.search(r"\*\*Phone:\*\*\s*(\S.*)", open(cv_md, encoding="utf-8").read()) if os.path.exists(cv_md) else None
    own = re.sub(r"\D", "", m.group(1))[-9:] if m else ""  # last 9 digits: same with 05… and +972 5…
    if len(own) < 9:
        return f"no phone number found in {cv_md} to compare with"
    parts = []
    for cmd in (["pdftotext", "-layout", pdf, "-"], ["pdftotext", "-raw", pdf, "-"], ["pdfinfo", pdf], ["pdfinfo", "-url", pdf]):
        try:
            parts.append(subprocess.run(cmd, capture_output=True, text=True, check=True).stdout)
        except (OSError, subprocess.CalledProcessError) as e:
            return f"could not read the PDF with {cmd[0]} ({type(e).__name__})"
    if not parts[0].strip():
        return "the PDF has no readable text, so it can't be checked"
    if any(own in re.sub(SEP, "", p) for p in parts):
        return "the PDF contains Lioz's phone number"
    if any(PHONE.search(p) for p in parts[:2] + parts[3:]):  # pdfinfo's dates and sizes aren't phone numbers
        return "the PDF contains something that looks like a phone number"
    return None


problem = pdf_phone_problem(args.pdf, os.path.join(args.job_search, "cv.md"))
print(f"CV PDF phone check: {'FAIL ' + problem if problem else 'no phone number'}")
fail |= bool(problem)

print("facts gate:", "FAIL" if fail else "PASS")
sys.exit(1 if fail else 0)
