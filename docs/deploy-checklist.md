# Deploy checklist: security headers (2026-11)

This covers the commit `security: send CSP and Permissions-Policy as HTTP headers` on branch `site-polish-2026-11`. Find it with `git log --oneline --grep "security: send CSP"`. Nothing here happens without Lioz's explicit OK: Amplify deploys whatever lands on `main`.

## What changes on the live site

| Header | Live today | After deploy |
|---|---|---|
| `Content-Security-Policy` | none (only a `<meta>` tag, where `frame-ancestors` is ignored) | sent as a header, with `frame-ancestors 'none'` and `script-src 'self'` (no `'unsafe-inline'`, no Umami) |
| `Permissions-Policy` | none | `camera=(), microphone=(), geolocation=(), payment=(), usb=()` |
| `X-Frame-Options`, `X-Content-Type-Options`, `Referrer-Policy`, HSTS | sent | unchanged |
| `X-XSS-Protection` | `1; mode=block` | removed (deprecated, ignored by current browsers, the CSP covers it) |
| `<meta http-equiv>` security tags | 6 tags in `index.html` | removed (the headers replace them) |
| `/.well-known/security.txt` | `Expires: 2026-01-19` (expired), obfuscated mailto | `Expires: 2027-11-18`, valid `mailto:lioz.akirav@gmail.com` |

The CSP is in `customHttp.yml`, which Amplify reads from the repo root at build time. `dev-server.py` now sends the same headers, so a local run enforces the same policy. It was tested that way: zero console errors on `/`, no CSP violations on the 404 page, and one real contact-form submit (fetch POST to `https://formspree.io/f/mdkkppjw`, HTTP 200, no violations).

## Before merging

1. Merge order: `site-refresh-2026-11` → `site-polish-2026-11` → `main`. The polish branch contains the refresh commits, so merging it alone is enough.
2. To ship the content without the headers, revert just the security commit on the branch first (`git revert <sha>`). The rest doesn't depend on it.
3. Optional, more cautious: in `customHttp.yml`, rename the key to `Content-Security-Policy-Report-Only` for the first deploy. Browse the live site for a day with DevTools open, then switch it back to enforcing.

## Verify after deploy

Run these once the Amplify build for `main` shows as succeeded.

1. **Headers on the page, the apex, a 404 and a static file:**
   ```bash
   for u in https://www.lioz.dev/ https://lioz.dev/ https://www.lioz.dev/no-such-page https://www.lioz.dev/src/css/styles.css; do
     echo "== $u"; curl -sI "$u" | grep -i -E "^HTTP|content-security-policy|permissions-policy|x-frame-options|strict-transport"
   done
   ```
   Expect each URL to show the CSP and Permissions-Policy values exactly as in `customHttp.yml`.
2. **security.txt:** `curl -s https://www.lioz.dev/.well-known/security.txt | grep -E "Expires|Contact"` should show `2027-11-18` and the plain mailto.
3. **Browser:** open https://www.lioz.dev in a Chrome incognito window with DevTools → Console open, then reload. Expect zero errors, and especially no `Refused to load…` or `Refused to apply…` messages. Then check:
   - the Inter font is used (headings look the same as before);
   - the photo and icons load;
   - on a phone-width window, the menu opens and closes.
4. **Contact form:** send one real test message and confirm it arrives in Formspree. This exercises `connect-src` and `form-action` for formspree.io.
5. **Framing:** the header check in step 1 is enough. To see it, any page with `<iframe src="https://www.lioz.dev">` should show a blocked frame.
6. **Optional external scan:** securityheaders.com or Mozilla Observatory (both are public services and receive only the site URL).
7. **If old headers still show:** the live `cache-control` has `s-maxage=31536000`. Amplify normally invalidates its CDN on deploy. If not, wait a few minutes and retry with `curl -sI -H "Cache-Control: no-cache"`, and check the build log.

## Roll back if something breaks

| Symptom | Likely cause | Quick fix |
|---|---|---|
| Fonts fall back to the system font | `style-src` / `font-src` | Check that Google Fonts URLs are allowed (they are today) |
| Contact form fails to send | `connect-src` / `form-action` | Formspree changed domain. Add the new origin |
| An image or embed is blocked | `img-src 'self' data:` | Add the new origin when you add external content |
| A new script is blocked | `script-src 'self'` | Self-host it, or add its exact origin (never `'unsafe-inline'`) |

- **Fastest, no git:** Amplify console → the app → branch `main` → Deployments → pick the previous successful build → **Redeploy this version**. This restores the old files and headers in minutes.
- **Through git:** `git revert <sha-of-security-commit>` on `main`, then push (needs Lioz's OK). The revert restores the `<meta>` CSP and the old `customHttp.yml` and `security.txt`.
- **One directive wrong:** edit only that directive in `customHttp.yml`, check it locally with `python3 dev-server.py 8765` + `node scripts/browser_check.mjs http://localhost:8765/ /tmp/check`, and redeploy.
