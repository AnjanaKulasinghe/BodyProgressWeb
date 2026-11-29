# SEO URLs and verification

## Canonical URL policy

The preferred homepage is `https://bodyprogress.koungasolutions.co.nz/`. The homepage document has one absolute canonical link to that URL and its Open Graph `og:url` uses the same URL. GitHub Pages serves `index.html` at both `/` and `/index.html`; because both paths use that document, both advertise `/` as canonical. Navigation to the homepage uses `/` (including section links), the web app manifest starts at `/`, and the sitemap lists only the homepage and standalone privacy policy. Section fragments are navigation targets, not separate sitemap pages.

The privacy policy is an independent page and self-canonicalizes to `https://bodyprogress.koungasolutions.co.nz/privacy.html`. Add a self-referencing absolute canonical to every future standalone HTML page. There is no terms page in this repository. No JSON-LD structured data is currently present; if it is added, homepage `url` and `@id` values must use the preferred homepage URL.

## Hosting behavior and limits

This repository is a static GitHub Pages site, identified by its `CNAME` and deployment documentation. GitHub Pages does not read Apache `.htaccess`, Nginx configuration, or Netlify `_redirects` files, and this repository has no edge/server redirect configuration. A permanent `/index.html` to `/` redirect therefore cannot be implemented safely from these static files. The canonical link is the supported consolidation signal here; it does not change the HTTP status or browser address. Do not add a JavaScript or meta-refresh redirect and describe it as a permanent redirect.

HTTPS enforcement is a GitHub Pages repository/domain setting, not a file in this repository. In the repository's Pages settings, confirm the custom domain is `bodyprogress.koungasolutions.co.nz`, the TLS certificate is active, and **Enforce HTTPS** is enabled. This setting should redirect HTTP to HTTPS at the hosting layer. DNS and deployment settings cannot be confirmed from this checkout.

## Crawl configuration

`robots.txt` allows crawling and advertises `/sitemap.xml`. The sitemap contains only indexable standalone canonical pages; do not add fragment URLs. Keep privacy and other standalone policy pages independently canonical. The custom 404 page is not a canonical substitute for a missing page.

After publishing, verify in a browser or with HTTP headers that:

1. `http://bodyprogress.koungasolutions.co.nz/` redirects to the HTTPS homepage.
2. `/` returns the homepage and contains exactly one canonical URL ending in `/`.
3. `/index.html` does not loop; it returns the same homepage with the root canonical. GitHub Pages cannot issue the requested path-specific 301 from this repository.
4. `/privacy.html`, `/robots.txt`, and `/sitemap.xml` return successfully, and the privacy page canonical remains `/privacy.html`.
5. In Search Console, inspect both homepage URLs and request recrawling after Google has fetched the changed files. A canonical signal is a hint; Google selects the canonical URL after recrawling.

## Regression check

Run from the repository root:

```sh
python3 scripts/check_seo.py
```

The check validates canonical tags, Open Graph URL, internal homepage links, JSON-LD URL consistency if present, sitemap entries, robots.txt, and the web app manifest start URL. It checks repository content, not live HTTP redirects or GitHub Pages settings.

## Deployment and verification (2026-11-30)

The SEO changes are on `main` in commit `d111a9e` (`Add SEO documentation, implement canonical links, and create regression checks for SEO compliance`). `git push origin main` completed with `Everything up-to-date`; the remote branch already contained this commit. Live responses matched the committed files.

Live verification results:

| Check | Result |
| --- | --- |
| `https://bodyprogress.koungasolutions.co.nz/` | HTTP 200; exactly one canonical, `https://bodyprogress.koungasolutions.co.nz/`; corrected `og:url` matches. |
| `/index.html` | HTTP 200, no redirect; exactly one canonical to the root homepage; `og:url` also uses the root. No loop. |
| `/privacy.html` | HTTP 200; exactly one independent canonical to `https://bodyprogress.koungasolutions.co.nz/privacy.html`. |
| `/sitemap.xml` | HTTP 200; lists the homepage and privacy page canonical URLs, without section fragments. |
| `/robots.txt` | HTTP 200; allows crawling and points to the live sitemap. |
| `http://bodyprogress.koungasolutions.co.nz/` | HTTP 301 to the HTTPS homepage, which returns HTTP 200. |
| SEO regression check | `python3 scripts/check_seo.py` passed locally. `git diff --check` passed. |

The change did not modify CSS, JavaScript, page content, animation code, or responsive rules. The live pages returned the expected content and successful responses. No browser screenshot or interactive browser session was available for a pixel-level or manual interaction comparison, so the visual/functional regression review is limited to the unchanged presentation/behavior files, link-target checks, and live HTTP checks.

The `/index.html` response intentionally remains HTTP 200 with the root canonical. GitHub Pages in this repository does not provide a safe path-specific permanent redirect configuration; this remains the documented hosting limitation. No redirect infrastructure or JavaScript redirect was added.
