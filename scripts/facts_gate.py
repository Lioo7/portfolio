#!/usr/bin/env python3
"""Facts gate: check the site's text against the CV never-claim rules.

Usage: python3 scripts/facts_gate.py [index.html] [--job-search ~/Documents/projects/job-search]

Checks visible text, meta/alt/title/aria-label attributes and JSON-LD (HTML comments are ignored):
  1. every forbidden_phrases / warn_phrases entry in <job-search>/config/cv-facts.json
     (case-insensitive substring, same as career-ops' gate)
  2. site-specific rules: React, AWS and Next.js may appear only in their allowed context,
     no em dashes, no stock verbs, no Hebrew characters, no budget-survey or live-survey links.
Exit 0 = pass, 1 = forbidden hit, 2 = usage error.
"""
import argparse, html, json, os, re, sys

ap = argparse.ArgumentParser()
ap.add_argument("page", nargs="?", default="index.html")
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
        window = text[max(0, m.start() - 200): m.end() + 40]
        ok = ("aws cloud practitioner essentials (course" in window) if pat == r"\baws\b" else (ctx in window)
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

print("facts gate:", "FAIL" if fail else "PASS")
sys.exit(1 if fail else 0)
