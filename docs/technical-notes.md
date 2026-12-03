# AI-Solution technical notes

[Architecture and database diagram](design-and-architecture.md) · [Fresh clean-clone verification](testing-and-evaluation.md) · [Project evidence and visual showcase](visual-showcase.md)

## Data and content

`content.py` holds services, case studies, articles and events. Each immutable record has a stable slug, category, summary, primary image, authored sections and optional related service. Project entries can display proposed technologies and the origin of their material. The approved photo derivatives and intrinsic dimensions are defined in [photography.py](../photography.py). The four assistant scenarios also live in the catalog. Edit this catalog and run the route tests to check links and references. Legacy fixed detail URLs permanently redirect to their corresponding examples.

Enquiries and reviews enter through Flask-WTF forms. The app stores validated enquiries and pending reviews in the relational database. SQLAlchemy handles parameter binding. Admin metrics are computed from stored rows. Records have explicit status handling. Approval, rejection, unpublishing and deletion are authenticated POST actions with CSRF validation. Deletion requires explicit confirmation.

| Data | Stored fields and use |
|---|---|
| Enquiries | Contact details, message, creation time and workflow status. The status/date index supports the admin list. |
| Reviews | Name, private email, optional company, rating, comment, creation time and moderation flags. The moderation/date index supports the public feed and admin filters. |
| Administrators | Unique username and password hash. Sign-in creates a time-limited session. |
| Rate counters | Keyed client fingerprint, attempt count and window start. The timestamp index supports expiry. |

## How the pages connect

| Page | Design and behavior |
|---|---|
| Home and About | The split editorial heading precedes the art-directed atrium photograph. Selected work precedes the browser-local assistant. About uses distinct introductory and mission photographs and preserves fictional scenario figures. |
| Solutions | Category and text filters narrow the catalogue. Homepage and catalogue share one numbered component with desktop disclosures and a mobile accordion. Native details keep all service links available without scripts. Each detail view uses the same approved photograph. |
| Our work | Filterable project cards open case studies with requirements, architecture, trade-offs and links to related solutions. |
| Insights | Search and pagination lead to full articles. Related recommendations connect articles to other reading and services. |
| Gallery | Project and event cards open a detail page or a separate native-dialog image viewer with captions, arrow keys and touch navigation. |
| Contact | The two-column form and privacy explanation lead to a submission confirmation. Flask validates the fields and stores the enquiry for the admin dashboard. |
| Reviews | The listing shows approved feedback. The accessible rating form creates a pending record for an administrator to moderate. |
| Administration | Sign-in leads to database-backed counts and status distributions. Enquiry filters lead to detail and status controls. Review moderation directly controls public visibility. |

## Configuration and deployment

- Copy [.env.example](../.env.example) as a starting point for environment settings. Export values or load them through the WSGI process manager. The Flask app reads environment variables.
- Use SQLite for a local demo. Back up any existing file before upgrading, stop app processes during migration, and run `flask --app app upgrade-db`. The upgrader creates an additional SQLite backup before the first schema change, adds nullable legacy review email and safe defaults, keeps records, and can be rerun. New tables include status/rating constraints. The in-place upgrade does not rebuild legacy tables to add those check constraints.
- For MySQL, install [deployment dependencies](../requirements-deploy.txt), create a dedicated database and a restricted application account, and set a SQLAlchemy `mysql+pymysql` URL with the necessary TLS options. Run `flask --app app init-db` for a fresh database. For a recovered database, take and verify a backup before passing `upgrade-db --mysql-backup-confirmed`.
- For deployment use `gunicorn --bind 127.0.0.1:8000 --workers 2 app:app` behind a reverse proxy that terminates HTTPS, enforces HTTPS redirects and request limits, and serves the configured host. Set `APP_MODE=production` and a unique `FLASK_SECRET_KEY` of at least 32 characters. Keep the secret consistent across workers. Set `TRUST_PROXY=1` only behind exactly one trusted proxy that replaces forwarded headers and blocks public access to the backend.
- Set `PUBLIC_BASE_URL` to the verified HTTPS origin only when public indexing is appropriate. The app emits canonical and social metadata and permits crawling eligible pages in that configuration. Preview instances and administrative responses use noindex. No public origin is bundled.
- Create an administrator using the interactive CLI. The app hashes passwords, renews the client session on login, applies a 30-minute session lifetime, protects administrative routes, and uses generic credential errors and temporary IP-keyed rate windows. Client addresses are represented by keyed hashes. Use network-level rate limiting for any public deployment. Schedule `flask --app app purge-rate-counters` daily to expire keyed IP fingerprints after one day.
- No external mail or tracking service is used. Keep live databases, secrets, backups and personal submissions outside the repository. Use fictional input in the demo.

## Visual precision comparisons

| Reported defect | Root cause and correction | Evidence |
|---|---|---|
| Permanently underlined Solutions dropdown | Nested links inherited the browser underline and the panel divided 384 px into two 179 px columns. Navigation links have their own default, hover and current states. The reference panel now measures 496 px, with two 227 px columns and room for all six titles on one line. | [Before](screenshots/precision/dropdown-before.webp) · [After](screenshots/precision/dropdown-after.webp) |
| Heavily underlined featured article | The linked heading inherited the global underline, rendered at display size. A shared heading-link style keeps the heading clickable with no default decoration. The featured title uses a dedicated scale, balanced wrapping and a separate reading action. Inline prose links remain visibly underlined. | [Before](screenshots/precision/featured-before.webp) · [After](screenshots/precision/featured-after.webp) |
| Misaligned Insights toolbar | The search field, native select and button had different minimum heights and intrinsic sizes. The toolbar now uses a shared 48 px public control height, a native select with a shared chevron, aligned labels, measured baselines and a wider search field. The admin layout uses the same system at 44 px. | [Before](screenshots/precision/filters-before.webp) · [After](screenshots/precision/filters-after.webp) · [Admin filters](screenshots/precision/admin-filters.webp) · [320 px](screenshots/precision/narrow-filters.webp) |

The comparison captures came from the running baseline and refined site under the same desktop viewport. The attachment contained the written defect descriptions; the baseline reproduces each one. Other improvements include context-specific link styles, tighter heading and supporting-copy groups, consistent focus and state styling, decorative SVG controls alongside native form semantics, and semantic administrator tables with labeled row and column headers. A final manual pass found the catalogue button wrapped at 320 px, so the three controls now stack at the narrowest widths. [Validation feedback](screenshots/precision/validation-feedback.webp) The approved photography, technical diagrams and database schema are unchanged.

[Desktop home](screenshots/precision/home.webp) · [Mobile home](screenshots/precision/mobile-home.webp) · [Solutions](screenshots/precision/solutions.webp) · [Portfolio](screenshots/precision/case-studies.webp) · [Contact](screenshots/precision/contact.webp) · [Admin dashboard](screenshots/precision/dashboard.webp)

## Verification

The clean `editorial-edition` baseline at `4ea5818` passed all 26 SQLite tests. The refinement passed the same 26. New Playwright checks enforce visible heading/navigation styles, correct menu positioning, native select presentation, aligned toolbar edges and labeled enquiry tables. The original content, assets, routes and database logic remain in place.

Chrome checked 18 routes at 320, 375, 390, 768, 820, 1024, 1440 and 1920 px. Playwright WebKit checked them at 390 and 1440 px. Both passed the workflows, checked 27 detail pages and followed 73 internal links. Both verified the revised 320 px toolbar on Solutions, Our Work and Insights. The visual audit captured and inspected 20 representative public and administrative views at eight widths plus seven opened states. Chrome axe found zero violations on 11 pages and six opened or validation states. Touch, reduced motion and JavaScript-disabled native search and service disclosure were checked. Firefox failed before loading the site when macOS denied its plugin process and the software compositor failed. Physical-device coverage remains unverified.

Lighthouse 12.6.0 used headless Chrome against the local Gunicorn preview. The homepage used the default mobile profile; Contact and Insights used the desktop preset.

| Page | Performance | Accessibility | Best practices | SEO | Largest contentful paint | Cumulative layout shift |
|---|---:|---:|---:|---:|---:|---:|
| Home, mobile | 95 | 100 | 100 | 66 | 2.6 s | 0 |
| Contact, desktop | 100 | 100 | 100 | 63 | 0.5 s | 0 |
| Insights, desktop | 100 | 100 | 100 | 66 | 0.5 s | 0 |

The prior mobile run scored 97 and measured 2.5 s LCP. The current run was two points lower, with zero layout shift in both editions. The preview disallows indexing.

## Earlier Editorial Edition verification

Run `python -m unittest -v` for the isolated suite. Browser verification is in [browser.cjs](../tests/browser.cjs). For a repeat run, create a disposable local database and admin, start a loopback server and set `AI_TEST_BASE_URL`, `AI_TEST_ADMIN_NAME`, `AI_TEST_ADMIN_PASSWORD` and `AI_TEST_BROWSER`. Install Playwright in an isolated development location and set `PLAYWRIGHT_MODULE` if it is outside the repository. Optional `AI_AXE_PATH` points to a local axe-core script and `AI_SCREENSHOT_DIR` collects real captures. The suite mutates its disposable fixture records.

**Baseline and regression.** The unchanged `professional-refinement` checkout at `a079290` passed 25 SQLite tests. The editorial branch passed 26 with Python 3.12.14 and Flask 3.1.3, including the new nominated-assets regression. The schema and workflow tests remain in place.

Chrome checked 18 representative routes at 320, 375, 390, 768, 820, 1024, 1440 and 1920px. Playwright WebKit checked those routes at 390 and 1440px. Both opened all 27 detail pages at mobile and desktop, followed 73 internal links, and passed the six operational workflows, six service selections, keyboard navigation, search, gallery and assistant checks. Neither run reported page errors or failed requests. Chrome axe found zero violations across 11 pages and five opened states. Supplemental checks passed touch, sticky-header anchor clearance, 2× hero source selection, reduced motion, and native no-JavaScript navigation, service disclosures, full search and gallery links. Firefox did not reach the site because macOS denied the Playwright Firefox plugin process and its software compositor failed. Physical devices and full WCAG conformance were outside the run.

**Lighthouse 12.6.0** used headless Chrome against a localhost Gunicorn preview, default emulated mobile for Home and the desktop preset for content pages.

| Page | Performance | Accessibility | Best practices | SEO | Largest contentful paint | Cumulative layout shift |
|---|---:|---:|---:|---:|---:|---:|
| Home, mobile | 97 | 100 | 100 | 66 | 2.5 s | 0 |
| About, desktop | 100 | 100 | 100 | 66 | 0.5 s | 0.001 |
| Contact, desktop | 100 | 100 | 100 | 63 | 0.4 s | 0 |

An initial mobile audit found 0.38 cumulative layout shift as the browser switched to the compact photo. Explicit responsive frame dimensions removed that shift in the repeat run. The preview deliberately disallows indexing. Hosted deployment and real TLS are outside this run. Historical benchmarks and MySQL verification remain in the preserved branches.

## Visual evidence

| Screen | Archived or previous edition | Editorial edition |
|---|---|---|
| Homepage | [Recovered coursework](screenshots/home.png) · [Product-led refinement](screenshots/refinement/home.webp) | [Desktop](screenshots/editorial/home.webp) · [Mobile](screenshots/editorial/mobile-home.webp) · [Navigation](screenshots/editorial/navigation.webp) |
| Services | [Previous catalogue](screenshots/refinement/solutions.webp) | [Catalogue](screenshots/editorial/solutions.webp) · [Selected service](screenshots/editorial/selected-service.webp) · [Detail](screenshots/editorial/assistant-service.webp) |
| About and assistant | [Previous assistant](screenshots/refinement/assistant.webp) | [About](screenshots/editorial/about.webp) · [Assistant](screenshots/editorial/assistant.webp) |
| Work and editorial | [Previous case study](screenshots/refinement/case-study.webp) | [Portfolio](screenshots/editorial/case-studies.webp) · [Case study](screenshots/editorial/case-study.webp) · [Insights](screenshots/editorial/insights.webp) · [Article](screenshots/editorial/article.webp) · [Gallery](screenshots/editorial/gallery.webp) |
| Public workflows | [Recovered contact](screenshots/contact.png) | [Search](screenshots/editorial/search.webp) · [Contact](screenshots/editorial/contact.webp) · [Reviews](screenshots/editorial/review-form.webp) |
| Administration | [Recovered dashboard](screenshots/admin-dashboard.png) · [Previous dashboard](screenshots/refinement/dashboard.webp) | [Sign-in](screenshots/editorial/admin-login.webp) · [Dashboard](screenshots/editorial/dashboard.webp) · [Enquiry](screenshots/editorial/enquiry.webp) · [Moderation](screenshots/editorial/moderation.webp) |

Captures are from the running application with a separate fictional database. The original academic edition, first professional redesign and product-led refinement remain in Git with their captures.

## Recovered sources and asset attribution

The original templates in the preserved Git branch, VS Code history, coursework source directory, requirements and client meeting records were consulted. The private report’s printed pp. 18–30 includes wireframe and implementation comparisons. Its compressed illustrations and mixed-provenance interface captures were retained as private reference. The existing sanitized academic captures above provide publication-safe examples.

- The six service titles and broad capabilities, automation article body and approach, eight portfolio listings, three event concepts, industry categories, example office hours, team role descriptions and historical company figures were recovered. The case study body exists for the original automation project. Most other historical portfolio or article entries were listing excerpts with placeholder images. Six original listing-only project concepts and three article listings received new editorial detail. The other short or overlapping original article listings were not republished as standalone pieces.
- The original About template had placeholder copy. The current company introduction and mission use the historical homepage and brief; the vision is a professional adaptation. Historical personal contact details, placeholder portraits, unverified author biographies and reviews without clear consent were excluded. The preserved contact form continues to accept fictional information.
- The editorial edition applies the approved `AI Solutions.` typographic treatment. The historical wordmark, monogram and glass artworks remain archived in Git.
- [Content catalog](../content.py) records one primary asset per service, case study, article or event. Ten case diagrams and two editorial diagrams remain as labeled concept material. Existing article and event illustrations were retained from the product-led refinement. They are illustrative and do not depict actual AI Solutions staff or events. The old glass hero, workplace stock-style illustration and service illustrations are archived.
- During the previous product-led refinement, the built-in image generation tool was used for two photographic sheets. The first prompt requested a contemporary workplace, a process-mapping desk, analysis materials and a hands-on prototyping session. The second requested a workshop, an empty conference stage, a product walkthrough and editorial scenes about knowledge, release procedures and KPIs. The selected photos were cropped into local, responsive WebP files under [static/images](../static/images/). [Inter and Manrope licenses](../static/fonts/) · [Bootstrap grid license](../static/vendor/bootstrap-LICENSE.txt)

### Editorial photography audit

All nine exact image IDs were downloaded through the source pages’ free download links on 4 December 2026. S01 and S04 matched the photographer, subject and URL in the approved brief, and no conflicting saved selection was found. The untouched originals are in the local ignored `instance/photography-originals/` folder. Only responsive derivatives under [static/images/editorial](../static/images/editorial/) are versioned. [Unsplash License](https://unsplash.com/license) · [Guidance on people, property and trademarks](https://help.unsplash.com/en/articles/2612329-releases-and-trademarks)

| Slot and source | Native dimensions and orientation | Website frame and focal detail | Local derivative names |
|---|---|---|---|
| P03 · [Jimmy Liu](https://unsplash.com/photos/modern-architectural-interior-with-curved-glass-ceiling-gxCpcrcoKF4) | 5584 × 8368, portrait, 2:3 | 2.4:1 desktop and 3:2 tablet/mobile, cut through the roof arc and balcony. The compact crop retains more of the lower railing. | `p03-wide-*.webp`, `p03-compact-*.webp` |
| S01 · [Vitaly Gariev](https://unsplash.com/photos/team-collaborating-with-sticky-notes-on-glass-wall-TSyD0nGc0Bs) | 3840 × 2160, landscape, 16:9 | Native composition in a neutral 4:3 index frame. People and sticky notes remain visible at both edges. | `s01-*.webp` |
| S02 · [Caroline Badran](https://unsplash.com/photos/person-working-on-a-laptop-at-a-desk-AJ3UrHe9HA8) | 4160 × 6240, portrait, 2:3 | Portrait contained in the shared 4:3 index. The screen and hands stay in the frame. | `s02-*.webp` |
| S03 · [Compagnons](https://unsplash.com/photos/website-wireframe-sketch-on-paper-4UGmm3WRUoQ) | 4048 × 3036, landscape, 4:3 | Native 4:3 preserves the paper, wireframe and pen. | `s03-*.webp` |
| S04 · [Taylor Vick](https://unsplash.com/photos/cable-network-M5tzZtFCOfs) | 3956 × 2220, landscape, 1.78:1 | Wide source contained. Both the dark edges and central racks remain visible. | `s04-*.webp` |
| S05 · [Stephen Dawson](https://unsplash.com/photos/turned-on-monitoring-screen-qwtCeJ5cLYs) | 2947 × 2121, landscape, 1.39:1 | Near-4:3 original contained so the screen edges and chart labels remain intact. | `s05-*.webp` |
| S06 · [Albert Stoynov](https://unsplash.com/photos/a-close-up-of-a-network-with-wires-connected-to-it-dyUp7WPu5q4) | 5890 × 3313, landscape, 16:9 | Left-weighted 3375 × 2551 crop follows the cables and Ethernet connector while excluding most equipment lettering. | `s06-*.webp` |
| A01 · [E Vos](https://unsplash.com/photos/modern-office-interior-with-glass-walls-and-walkways-V_yQ8IyCmYY) | 4770 × 6361, portrait, 3:4 | Natural portrait in the About introduction to retain all levels of walkways. | `a01-*.webp` |
| A02 · [David Kristianto](https://unsplash.com/photos/modern-office-space-with-people-working-at-desks-sXYBmejEK8U) | 6240 × 3512, landscape, about 16:9 | Natural wide frame for the About mission; shows the desks and layout. | `a02-*.webp` |

EXIF orientation is 1 on all nine downloads. Only P03 and S06 required spatial crops. WebP variants preserve original colours and contain no source EXIF metadata. Each service shares its image only across its own index and detail views. Stock subjects, interiors and equipment are illustrative. Recognizable people in S01 are shown in a fictional portfolio context. Separate model or property releases were not independently obtained or verified for a future promotional use. The approved stock images retain the terms of the linked source license, separate from repository code.

All nine placements were visually reviewed at the eight requested widths, and all 27 detail covers were checked at 390, 820 and 1440px. The virtual-assistant portrait stays centered on a neutral backing, the other service subjects retain their native frames or selected crop, and the index reserves the same space when the selection changes. Retained article and event covers remain in their provided proportions; technical diagrams use intrinsic proportions or containment so labels are preserved. The homepage’s two art-directed forms were tested at 1× and with 2× browser source selection.
