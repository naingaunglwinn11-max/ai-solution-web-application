# Requirements traceability

Source · Original CET333 Requirements Specification Document and portfolio requirements section, printed pp. 4–5. The client meeting figures and notes were reviewed alongside the separate meeting documents. The table describes the later professional edition.

| ID | Original requirement | Professional implementation | Verification and limits |
|---|---|---|---|
| FR-01 | Introduce company and mission | Home and About explain the fictional Sunderland company and its employee experience focus. | Route and browser checks. |
| FR-02 | Detailed software solutions | Six individually linked solutions at `/services/<slug>`. | All six routes, slugs and links checked. |
| FR-03 | Showcase projects | Ten explicitly fictional case studies with filterable category views, architecture descriptions and related solutions. | Route tests and browser filter → case study → solution journey. |
| FR-04 | Publish ratings and feedback | Reviews require a name, private email, rating and comment. Administrator approval controls public visibility. | Isolated submissions and approve, unpublish, reject and delete tests. |
| FR-05 | Articles and industry updates | Eight articles with their own paths, categories, query search, listing pagination and related articles. | All routes open distinct content. Search, pagination and article journey tested. |
| FR-06 | Visual showcase of projects and products | Gallery links to project case studies, assistant concept and three example events with captions and a lightbox. | Links and event pages covered by route tests. |
| FR-07 | Contact enquiries | Flask-WTF validates contact fields. SQLAlchemy stores the normalized dial code and number, country and enquiry. | Validation, persisted data and public form → admin journey covered. Email notifications were outside scope. |
| FR-08 | Secure administration | Password-protected admin detail, status, search, date filters, review moderation and POST-confirmed deletion. | Authentication, authorization, throttling, CSRF and admin workflows tested. Published editorial content is maintained in code. |
| FR-09 | Database-backed management | SQLAlchemy for enquiries, reviews, administrators and rate counters. Content is held in a structured Python catalog. | SQLite persistence, constraints and repeatable backed-up migration tested. See engine verification in the technical notes. |
| NFR-01 | Mobile, tablet and desktop | Responsive CSS, a sticky navigation header and a numbered service selector that becomes an accordion. | Browser width checks and screenshot inspection. |
| NFR-02 | HTTPS-compatible protection | Production secret and secure-cookie requirements, optional trusted proxy, CSP and HSTS on HTTPS. | Production configuration tested with a trusted HTTPS proxy header. Real certificates and hosted TLS termination need deployment verification. |
| NFR-03 | Performance and navigation | Local fonts and grid, optimized WebP, responsive layouts and dimensioned images. | Browser requests and Lighthouse results recorded in the technical notes. |
| NFR-04 | Accessible UI | Semantic sections, labeled fields, error announcements, radio ratings, visible keyboard focus and reduced-motion styling. | Automated checks and selected keyboard journeys. Full WCAG conformance requires independent evaluation. |
| NFR-05 | Maintainability and scalability | Central catalog, shared Jinja components, bounded pagination, indexed status queries and a repeatable schema upgrade. | Test suite and documented setup. Capacity and uptime were not load-tested. |
| NFR-06 | Major browser behavior | Standard links, forms, fieldsets and progressively enhanced navigation. | Refer to the browser engine and viewport results in the technical notes. |

The client asked for missing images and content to be completed, alignment and colours to be corrected, individual service detail pages, usable portfolio and blog pages, moderated reviews and thorough testing. The editorial templates use a neutral Inter design, nine approved Unsplash photographs and preserved project diagrams. The original routes and operational requirements remain in place. Asset provenance and screenshot comparisons are in the technical notes.

The wishlist included chatbot, maintenance, analytics, search, multilingual support, SEO and reliability. The professional edition adds catalog search, technical metadata and database-derived administrative counts. The assistant uses four browser-local scripted scenarios. Multilingual content, visitor analytics, hosted uptime and a live inference service remain outside the demonstration.

## Reliability, SEO and wishlist

The separate original specification explicitly lists eight non-functional lines. The six core rows above preserve the previous portfolio matrix. SEO and reliability are tracked here alongside the wishlist, which listed five additional items.

| ID | Requested capability | Current status and evidence |
|---|---|---|
| NFR-07 | Basic on-page SEO | Descriptive titles, metadata, canonical and sitemap configuration. The localhost audit covers technical checks. Public indexing needs a verified origin. |
| NFR-08 | Reliability and uptime | Repeatable startup, migration and verification procedures are documented. Hosted uptime and recovery under load are unmeasured. |
| FUT-01 | AI chatbot | Four scripted Workplace Assistant scenarios run in the browser. Live model inference remains outside the scope. |
| FUT-02 | Maintenance and support | The catalogue, deployment instructions and tests support future maintenance. The scenario has no active maintenance contract. |
| FUT-03 | Analytics and reporting | Database-backed operational counts are available to administrators. Visitor tracking and behavioral analytics remain future work. |
| FUT-04 | Search | The global search covers public catalogue content. Insights also has its own listing search, tested in the browser. |
| FUT-05 | Internationalization | English content and an international dial code selector are available. Translated site content remains future work. |

The original brief specified no customer sign-in and an authenticated staff area. It expected HTTPS, a responsive frontend and a Flask and relational database implementation. The recovered code uses Flask sessions and Werkzeug password hashes. The local demo defaults to SQLite with a configurable MySQL option. The academic documents mention several database and authentication choices at different stages. [Current implementation](design-and-architecture.md)

## Simulated client engagement

| Meeting | Feedback and decision | Current evidence |
|---|---|---|
| 23 October 2025 · Initial discussion | Agree public audiences, company pages, visitor enquiry fields, secure staff access and a responsive visual direction. The date comes from the dated schedule. | Requirements above and [the contact-to-admin workflow](visual-showcase.md#feature-recordings). |
| 16 December 2025 · Prototype review | Complete content and images, fix alignment and color, add linked service details, finish portfolio and articles, and require administrator approval before publishing reviews. | [Current service detail, case studies, articles and moderation](visual-showcase.md). |
| 1 January 2026 · Documentation and handover | Confirm requirements, engagement, schedule, methodology, design, evaluation, deployment and reflection as handover evidence. | [Planning record](project-management.md), [evaluation](testing-and-evaluation.md) and [deployment instructions](technical-notes.md#configuration-and-deployment). |

Sources include the archived CET333 requirements specification, the submitted report pp. 4–11 and the three simulated meeting records. Public summaries retain decisions and dates. Signature blocks and private identities are withheld.

## Feedback to delivery

| Original prototype feedback | Implementation response | Verification and status |
|---|---|---|
| Complete imagery and missing content | The editorial edition fills gallery, service, case and article records with labeled imagery and local assets. | [Image route and asset tests](../test_app.py#L123) and [visual inspection](visual-showcase.md). Verified on the current edition. |
| Improve alignment and colors | Shared layout, heading and control styles establish a consistent hierarchy. The later editorial palette is a redevelopment decision. | [Before/after comparisons](technical-notes.md#visual-precision-comparisons). Verified visually and across the tested widths. |
| Make each service open a detail page | `/services/<slug>` maps distinct catalog entries to individual pages. | [Route and fallback link tests](../test_app.py#L78). Verified across the six services. |
| Complete portfolio and blog | Catalog slugs, category filters, insights search and related links connect listings to individual pages. | [Filters, pagination and links test](../test_app.py#L110). Verified. |
| Show reviews only after approval | `/reviews` creates a pending review. Authenticated `/admin/reviews` controls approval. Approved reviews appear publicly with their email omitted. | [Pending visibility test](../test_app.py#L185) · [Moderation and logout test](../test_app.py#L200) · [Browser recording](demos/review-moderation.webm). Verified. |
| Verify final functionality and prepare handover | Document local setup, application behavior, limitations and evidence. | [Clean-clone verification](testing-and-evaluation.md) and [delivery case study](project-management.md). Verified locally. |

## Executable test references

The labels in these tables are traceability IDs assigned for the portfolio. The original specification used headings and bullet points.

| Requirements | Routes or implementation | Verification |
|---|---|---|
| FR-01 to FR-03 | `/`, `/about`, `/services/<slug>`, `/portfolio/<slug>` | [Public page and distinct detail tests](../test_app.py#L72) |
| FR-04 | `/reviews`, `/admin/reviews` and the review model | [Visibility, validation and admin tests](../test_app.py#L185) |
| FR-05 and FUT-04 | `/blog`, `/blog/<slug>`, `/search` | [Search, pagination and related content tests](../test_app.py#L101) |
| FR-06 | `/gallery`, events, image dialog | [Gallery routing test](../test_app.py#L88) and [browser workflows](testing-and-evaluation.md) |
| FR-07 | `/contact` and enquiry model | [Persistence and invalid input tests](../test_app.py#L167) |
| FR-08 and FR-09 | Administrator sign-in, enquiries, moderation and relational models | [Administration and constraint tests](../test_app.py#L200) · [Migration test](../test_app.py#L325) |
| NFR-01, NFR-03, NFR-04, NFR-06 | Shared templates, style sheets, public pages and admin UI | [Viewport, browser, axe and Lighthouse results](testing-and-evaluation.md) |
| NFR-02 and NFR-07 | Session protections, proxy configuration and public metadata | [Headers and local indexing test](../test_app.py#L274) · [Trusted HTTPS proxy test](../test_app.py#L304) |
| NFR-05 and NFR-08 | Modular catalogue, indexed models and startup instructions | [Repeatable migration check](../test_app.py#L325) and local startup. Load capacity and long-term uptime remain unmeasured. |
