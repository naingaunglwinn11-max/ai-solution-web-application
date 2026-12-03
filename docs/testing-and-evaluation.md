# Testing and evaluation

## Original coursework evidence

The submitted CET333 report describes route, form, usability, responsive, accessibility and performance checks. Reviewable originals include the [navigation test table](academic-evidence/test-table-navigation.webp) and [administrator sign-in table](academic-evidence/test-table-admin-login.webp). The administrator table includes a note about decorative shapes. Page 44 of the report claims roughly 500 checks, some loads under two seconds and Lighthouse accessibility above 90. The underlying evidence is a set of retrospective tables rather than an independently rerunnable test suite. Portable Lighthouse exports and a complete run log for the reported total were unavailable.

The coursework evidence and professional edition below cover different snapshots of the project.

## Fresh clean-clone verification

Tested application source `edeb676` on 4 December 2026 using a fresh local clone, Python 3.12.14 in a new virtual environment and an isolated SQLite database. The verification installed the pinned development and deployment dependencies, ran `pip check`, initialized the SQLite schema, created an administrator through the interactive CLI, seeded fictional records and served the clone with Gunicorn.

| Check | Observed result |
|---|---|
| Dependency installation and startup | Both manifests installed, dependency consistency check passed, schema and optional seed initialized, and the local Gunicorn server responded. |
| Python suite | **26/26 passed.** Coverage includes public and detail routes, search and filters, protected admin access, CSRF, rate limits, form validation, persisted contact data, enquiry actions, review moderation and the SQLite migration path. |
| Chromium | Verified six core workflows and navigation, search, six service selections, assistant and gallery behavior. Checked 18 routes at 320, 375, 390, 768, 820, 1024, 1440 and 1920 px. |
| Playwright WebKit | Verified the same core workflows and behaviors. Checked 18 routes at 390 and 1440 px. |
| Both browser engines | Checked 27 individual detail pages at mobile and desktop widths and followed 73 internal links. The run logged zero page errors or failed requests. |
| Firefox | Playwright Firefox timed out during launch after macOS denied access to its plugin process and the graphics compositor failed. Cross-browser coverage stays limited to the two passing engines. |
| Accessibility | Chromium axe reported zero violations across 11 scanned routes, including sign-in, the administrator dashboard and enquiry detail. Automated coverage and selected interactive checks leave full WCAG conformance unverified. |
| Workflow recordings | Three clips verified the enquiry status after persistence, review visibility after approval and the scripted assistant response and reset. [Recordings and screenshot alternatives](visual-showcase.md#feature-recordings) |

Main browser checks include form submission and validation, administrator sign-in, contact-to-admin persistence, review moderation, responsive navigation and gallery keyboard control. Earlier editorial work also verified reduced motion, JavaScript-disabled service selection and the revised narrow-width filters. [Earlier edition verification](technical-notes.md#verification)

### Lighthouse local measurements

Lighthouse 12.6.0 in headless Chrome against the isolated Gunicorn server. The homepage used the default mobile profile. Contact and Insights used desktop presets.

| Page | Performance | Accessibility | Best practices | SEO | LCP | CLS |
|---|---:|---:|---:|---:|---:|---:|
| Home, mobile | 95 | 100 | 100 | 66 | 2.57 s | 0 |
| Contact, desktop | 100 | 100 | 100 | 63 | 0.45 s | 0 |
| Insights, desktop | 100 | 100 | 100 | 66 | 0.47 s | 0 |

The local preview advertises `noindex` and lacks a public canonical origin. Scores are lab measurements. Field performance, hosted indexing, production TLS, load capacity and physical-device coverage remain unverified. A prior local MySQL 8.4.13 verification is documented separately; this clean-clone run used SQLite. [Configuration and current deployment procedures](technical-notes.md). The earlier `a079290` technical notes record 21 shared MySQL tests from the first professional edition.

## Reproduce the browser checks

Use a disposable SQLite file and a test administrator created through the CLI. Start Flask on the loopback interface and use the same database configuration for the CLI and server. The browser script creates and updates synthetic submissions.

```sh
npm install --prefix instance/browser-tools playwright@1.62.1 axe-core@4.10.3
instance/browser-tools/node_modules/.bin/playwright install chromium webkit
export PLAYWRIGHT_MODULE="$PWD/instance/browser-tools/node_modules/playwright"
export AI_AXE_PATH="$PWD/instance/browser-tools/node_modules/axe-core/axe.min.js"
export AI_TEST_BASE_URL=http://127.0.0.1:5000
export AI_TEST_ADMIN_NAME=local-admin
read -rs AI_TEST_ADMIN_PASSWORD
export AI_TEST_ADMIN_PASSWORD
AI_TEST_BROWSER=chromium node tests/browser.cjs
AI_TEST_BROWSER=webkit node tests/browser.cjs
unset AI_TEST_ADMIN_PASSWORD
```

Enter the test administrator password at the silent `read` prompt. Set `AI_CHROME_PATH` to an installed Chrome binary to match the Chrome run. The axe scan covered home, solutions, one solution detail, portfolio, insights, gallery, contact, reviews, admin sign-in, the admin dashboard and an enquiry detail.
