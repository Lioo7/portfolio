# lioz.dev review and plan (2026-11)

Reviewed on branch `site-refresh-2026-11` after the content sync (commits 505b455, 8681efb), from two points of view: a tech recruiter screening for Python backend and AI application roles in Israel, and a senior engineer opening the site from a CV. Nothing here is implemented except where noted. Every content suggestion below uses only facts already in `cv.md` / `article-digest.md`.

How it was checked: local server (`python3 dev-server.py 8765`); headless Chrome over CDP for screenshots and console capture (desktop 1440 px, mobile 390 px, mobile with `prefers-color-scheme: dark`); Lighthouse 12.8.2 (mobile and desktop presets) against localhost; `curl -sI` against the live site for the real headers; htmlhint with the repo config.

Screenshots: [`site-review-2026-11/`](site-review-2026-11/). The full-page shots show the fixed nav partway down the page. That comes from the capture method, not the site.

| | Desktop, first screen | Mobile, first screen |
|---|---|---|
| Before (main) | ![](site-review-2026-11/before-desktop-fold.png) | see `before-mobile-full.png` |
| After (branch) | ![](site-review-2026-11/after-desktop-fold.png) | ![](site-review-2026-11/after-mobile-fold.png) |

## 1. First impression in 10 seconds

**What's clear now:** name, "Software Engineer", and one line saying Python backend, data-heavy systems, schema to API and UI. The old "full-stack… cybersecurity" positioning is gone, so the site no longer pulls against the CV.

**What's missing:**
- **No proof on the first screen.** The two strongest facts, a production research platform (84 surveys, about 3,900 respondents) and a paper presented at an AAMAS 2026 workshop, only show up a screen and a half down. A recruiter who gives it 10 seconds sees a name and a sentence.
- **About 60% of the first screen is empty gradient** (the hero is `min-height: 100vh` with centered content). On a 1440×900 screen, nothing below the buttons is visible.
- **No direct paths.** There's no GitHub or LinkedIn in the hero, no email, and no CV download. The only exits are "View My Projects" and "Get in Touch", and the latter leads to a form.
- **Nothing about what you're looking for or where.** The CV has Tel Aviv, and the digest has "authorized to work in Israel" and "start: immediately". The site says neither.
- **Senior engineer view:** the first thing they want is code. Mi Im Mi and etf-quality-screen have good public repos, but you have to scroll to the fourth section to find them.

## 2. Content and structure (Python backend / AI application roles, Israel)

**Order.** The current order is Hero → About + Skills → Experience → Projects → Education → Contact. On mobile, the Skills block (four stacked cards with bullet lists) sits between the hero and Experience, so Experience starts several screens down. Recruiters scan role, company and dates first. Suggested order: Hero (with proof) → Experience → Projects → Skills (compact) → Education & Service → Contact.

**Add (all sourced):**
- A hero proof line. For example: "Main developer of a production research platform (84 surveys, about 3,900 respondents) · Paper presented at an AAMAS 2026 workshop" (base-backend summary + Ariel bullet 1).
- For AI application roles, make the "model generates, code enforces" idea visible. It's the CV's AI framing, and right now it sits only in the Shakelach card and the last line of About. The Mi Im Mi agent pipeline (parallel research agents, a separate verifier agent, blind back-translation with 8 of 373 items flagged) is in `cv.md` and is a strong, concrete story. Today the card says only "Claude Code".
- A CV PDF download, so the recruiter gets the same document the ATS has. Needs your decision: which variant, and whether a public copy is OK.
- Location and a one-line "looking for" statement in Contact (decision).
- A budget-survey project card with a repo link, but **only after** the README fix in `job-search/docs/backlog.md`. Until then, the never-claim rule blocks the link.

**Cut or demote:**
- **Malware-Detection.** A one-sentence card ("Genetic algorithms on dependency graphs") looks thin next to the others and isn't aimed at backend or AI roles. Per `_custom.md`, it belongs only to security or ML targets. Move it to a one-line "Earlier work" list or cut it (decision).
- **Contact copy** ("always interested in connecting with fellow developers… feel free to reach out!") is generic and written for peers, not hiring.
- **Skills as four bordered cards** take a lot of space for 21 items. Use plain comma lines, as on the CV.

**Keep:** the photo (your call, done), the writing and podcast line (good human signal and evidence of English, low in the page), and the Education & Service block with the CV service line verbatim.

## 3. UX and UI

- **Typography.** Inter at sensible sizes for the hero and headings. Body text in cards and timeline meta is small (0.875 to 0.95 rem) and light gray (`#4B5563` on `#f8fafc`). It's readable, but dates and company names look like fine print when they should be scannable. Make `.timeline-meta` darker and give the dates more weight.
- **Spacing and hierarchy.** Every section title is the same centered H2, so the page has no visual rhythm and reads as a long single column. "Technical Skills" is an H2 nested inside the About section, which also causes the Lighthouse heading-order failure.
- **Projects grid (desktop).** Three columns are cramped. In the Mi Im Mi card, "View Code" wraps onto two lines (see `after-desktop-full.png`), and the cards end up with very different heights. Two columns, or one wide featured card for Mi Im Mi, would fix this.
- **Mobile.** No horizontal scroll at 390 px (scrollWidth equals clientWidth). The hero stacks well. The page is long (about 8,000 px), mostly because of the Skills cards and the form.
- **Dark mode.** None. The dark-scheme emulation renders the identical light page (`after-dark-fold.png`). The colors are already CSS tokens on `:root`, so adding a `prefers-color-scheme: dark` token set is contained work.
- **Accessibility** (Lighthouse 98, the same as main after fix 8681efb):
  - The nav toggle has no initial `aria-expanded` or `aria-controls`. `main.js` reads `null`, so the first click opens the menu but sets `aria-expanded="false"`, and screen readers hear the opposite state from then on.
  - The skip link peeks out at the top-left on every load. It's positioned at `top: -40px`, but it's taller than 40 px (visible in every screenshot).
  - Heading order jumps from H2 to H4 in Skills.
  - There's no `prefers-reduced-motion` guard on the hero animation and no `:focus-visible` style for links and buttons (the browser default only).
  - Fixed in this run: inline links are now underlined (WCAG 1.4.1), and the photo alt is now "Lioz Akirav".

## 4. Code quality

**Structure and dependencies.** One static `index.html`, one stylesheet, two small scripts, and no runtime dependencies. This is the right size for a personal site, and it's easy to keep correct. `package.json` scripts are placeholders (`validate` and `test` just echo).

**CI** (`.github/workflows/ci.yml`) can't fail:
- htmlhint and stylelint both end in `|| true`.
- The JS check echoes on a syntax error instead of exiting.
- The report step prints ✅ unconditionally.
- stylelint's config extends `stylelint-config-standard`, which only CI installs globally, so it can't run locally.

**Performance** (Lighthouse, localhost):

| | Perf | A11y | Best practices | SEO | FCP | LCP | TBT | CLS |
|---|---|---|---|---|---|---|---|---|
| Mobile | 92 | 98 | 93 | 100 | 2.7 s | 2.7 s | 0 ms | 0 |
| Desktop | 99 | 98 | 93 | 100 | 0.8 s | 0.8 s | 0 ms | 0 |

- Mobile FCP and LCP come from the render-blocking Google Fonts stylesheet. It's preloaded and then loaded again, and there's a third-party connection before the first paint. Self-hosting an Inter subset (woff2) or using the system stack would remove it.
- The profile `srcset` lists `profile.png` (426 KB) and `profile-600.webp` (23 KB) both as `600w`, a duplicate descriptor. The PNG is also the `og:image`.
- Localhost numbers leave out Amplify's CDN, and the live `cache-control: max-age=0` means every visit revalidates.

**SEO and meta.**
- `robots.txt` disallows `/src/` (the CSS and JS Google needs to render the page) and `/public/assets/` (favicons).
- There's no `<link rel="canonical">`, and both `lioz.dev` and `www.lioz.dev` return 200 with no redirect.
- No `twitter:card`. `og:image` is the square profile PNG with no dimensions, not a 1200×630 card.
- `/sitemap.xml` returns 302.
- The meta keywords tag is ignored by search engines.
- JSON-LD `Person` is now accurate (no `worksFor`).

**Security headers** (live, from `curl -sI https://www.lioz.dev/`):
- Present: HSTS, `X-Frame-Options: DENY`, `nosniff`, `Referrer-Policy`, and `X-XSS-Protection: 1; mode=block`. The last one is deprecated, and current advice is to drop it or send `0`.
- **Missing: a `Content-Security-Policy` header and a `Permissions-Policy` header.** The CSP exists only as a `<meta>` tag, where browsers ignore `frame-ancestors`, and Chrome logs two errors for the meta X-Frame-Options and frame-ancestors. `script-src` allows `'unsafe-inline'`, which the page doesn't need: there are no inline scripts apart from JSON-LD, and JSON-LD isn't executed.
- `.well-known/security.txt` expired on 2026-01-19, and its `Contact: mailto:lioz.akirav[at]gmail[.]com` isn't a valid URI under RFC 9116.

**Console errors on every load** (same on main and on the branch, 7 entries):
- Two errors from the meta-delivered headers.
- The Umami script is blocked by the CSP. `analytics.umami.is` now redirects to `cloud.umami.is`, and the site ID is still the placeholder `your-umami-id`, so analytics has never worked.
- `main.js` registers `/service-worker.js`, which doesn't exist (404).

These are also what cost Best Practices its 7 points.

## 5. Top 10 changes, ranked by impact and effort

Size: S = under an hour, M = a few hours, L = a day or more. 🎯 = needs your taste or decision.

| # | What | Why | Size | 🎯 |
|---|---|---|---|---|
| 1 | **Hero with proof.** Add one sourced proof line (production platform numbers + AAMAS 2026 workshop paper) and GitHub/LinkedIn links, and shrink the hero from `100vh` so Experience starts on the first screen. | Recruiters decide in seconds, and today the first screen holds a name and a sentence. | S | 🎯 wording |
| 2 | **Contact for hiring.** Replace the generic copy with location + a "looking for" line, add an email link, and optionally a CV PDF download. | It turns the visit into a contact. It's the only real call to action. | S | 🎯 email, CV, wording |
| 3 | **Reorder and compact.** Hero → Experience → Projects → Skills (comma lines, as on the CV) → Education → Contact. Fix the H2/H4 nesting. | Experience moves several mobile screens higher, and the page matches how recruiters scan. | S | 🎯 light |
| 4 | **Clean console.** Remove the service-worker registration. Configure Umami (ID + `cloud.umami.is` in the CSP) or remove it. | Seven console errors on every load. A senior engineer who opens DevTools sees them first. | S | 🎯 keep analytics? |
| 5 | **Real security headers.** Move the CSP (without `'unsafe-inline'` for scripts) and Permissions-Policy into `customHttp.yml`, remove the meta versions and `X-XSS-Protection`, and renew `security.txt` with a valid contact. | The site claims "Enhanced security features" in its README, but the live site sends no CSP. | S–M | needs deploy OK |
| 6 | **Accessibility fixes.** Nav `aria-expanded`/`aria-controls` (state is inverted today), skip link offset, `:focus-visible`, `prefers-reduced-motion`. | Real screen-reader bug, cheap to fix. | S | |
| 7 | **Projects for the target roles.** Two-column grid. Tell the Mi Im Mi agent story (verifier agent, back-translation). Move Malware-Detection to "Earlier work" or cut it. Add a budget-survey card once its README is fixed. | It's the strongest evidence for AI application roles, and today it's one tag. | M | 🎯 cut/keep, blocked item |
| 8 | **SEO basics.** Unblock `/src/` and `/public/assets/` in robots.txt. Add canonical + apex→www redirect, a `twitter:card`, and a 1200×630 OG image. Fix or remove `/sitemap.xml`. | It controls how the link looks in LinkedIn and WhatsApp previews, where recruiters share it. | S (image M) | 🎯 OG image |
| 9 | **CI that can fail.** Remove `|| true`. Add the facts gate, link check and htmlhint (scripts now in `scripts/`). Pin stylelint config as a devDependency. | Keeps the site from drifting from the CV again, which is what this run had to fix by hand. | M | |
| 10 | **Dark mode + font loading.** Dark token set under `prefers-color-scheme`. Self-host an Inter subset (or use the system stack). Fix the profile `srcset`. | Polish. Mobile FCP 2.7 s → under 1.5 s is likely, and dark mode is expected on a dev site. | M | 🎯 palette |

If you do only five: 1, 2, 3, 4, 5. Together they're about half a day, and except for 5's deploy step, none of them depends on anything outside this repo.
