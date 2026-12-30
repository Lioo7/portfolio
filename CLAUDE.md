# lioz.dev

## Purpose and facts
- lioz.dev is linked from Lioz's CV and must never contradict it.
- Source of truth for facts: `~/Documents/projects/job-search/cv.md` and `article-digest.md` (current CV tag: `base-v1.12`). Never-claim list: `modes/_custom.md` and `config/cv-facts.json` in the same repo.
- Read them before changing any factual text. Never invent anything. If a fact can't be sourced, leave an `<!-- [ASK LIOZ] … -->` comment instead of guessing.
- Treat job-search as read-only from this repo.
- Site-specific rules from the CV:
  - Ariel is "2024 – 2026" (years only, never "Present").
  - No React, AWS or Next.js as skills (React only in the voting-system bullet, AWS only in the course line, under the "Course" label, never as a certification, Next.js only in the Shakelach tags).
  - No link to Shakelach (private repo), budget-survey or the live survey site.
  - The voting system stays unnamed.
  - The service line is used verbatim.
- `public/Lioz-Akirav-CV.pdf` (the "Download CV" button) is a copy of `job-search/output/web/Lioz-Akirav-CV.pdf`, the version without a phone number. Copy it again after every new CV tag, and never use a PDF from another folder.

## Deploy
- AWS Amplify deploys `main` (`amplify.yml`). Security headers (CSP included) live only in `customHttp.yml`, never in `<meta>`. `dev-server.py` sends the same headers locally. Header changes follow `docs/deploy-checklist.md`.
- Work on branches. Never push, merge to `main` or deploy without Lioz's explicit OK.

## Stack
- Static HTML/CSS/vanilla JS, no build step, no runtime dependencies. Keep it that way unless Lioz decides otherwise.
- All content is hand-written in `index.html`.

## Run and verify
- `python3 dev-server.py 8765` serves at http://localhost:8765 (serves `404.html` for missing paths).
- Before committing content changes, run all four:
  1. `python3 scripts/facts_gate.py`: cv-facts.json phrases + site rules + no phone number in the CV PDF (needs `pdftotext` and `pdfinfo` from poppler). Must say PASS.
  2. `bash scripts/check_links.sh`: needs the server running. LinkedIn 999 and Medium 403 are bot-blocking, not failures.
  3. `node scripts/browser_check.mjs http://localhost:8765/ <scratch>/after`: screenshots + console issues (Chrome.app, Node 22+). Expect 0 issues (the baseline since `site-polish-2026-11`).
  4. `npx -y htmlhint@1.1.4 --config .htmlhintrc index.html`
- Optional: `npx -y lighthouse@12.8.2 http://localhost:8765/ --chrome-flags="--headless=new"` (set `CHROME_PATH` to Chrome.app). Baseline: mobile 91-95/100/100/100 (performance varies run to run, Google Fonts block first paint), desktop 98/100/100/100.
- CI (`.github/workflows/ci.yml`) can't fail today (`|| true`), so don't rely on it.

## Style (same rules as the CV)
- No em dashes, no semicolons in bullets, and none of: spearheaded, leveraged, orchestrated, honed, streamlined.
- Specific numbers from the sources ("84 surveys", "over 230 tests"), no adjectives in place of facts, Latin-only project names.
