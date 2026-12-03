# Visual showcase

## Original design and version history

The wireframes are original raster exports preserved in the CET333 Solution Design Documentation. The editable design board was unavailable. The early homepage is cropped from the original submitted screenshot to show the hero and navigation without the lower section; the historical review form is the original blank state.

| Original design area | Wireframes |
|---|---|
| Discovery | [Home](academic-evidence/wireframe-home.webp) · [Solutions](academic-evidence/wireframe-services.webp) · [Service detail](academic-evidence/wireframe-service-detail.webp) |
| Work and editorial | [Portfolio](academic-evidence/wireframe-portfolio.webp) · [Case study](academic-evidence/wireframe-case-study.webp) · [Insights](academic-evidence/wireframe-insights.webp) · [Article](academic-evidence/wireframe-article.webp) · [Gallery](academic-evidence/wireframe-gallery.webp) |
| Submissions | [Contact](academic-evidence/wireframe-contact.webp) · [Reviews](academic-evidence/wireframe-reviews.webp) · [Review form](academic-evidence/wireframe-review-form.webp) |
| Administration | [Sign-in](academic-evidence/wireframe-admin-login.webp) · [Dashboard](academic-evidence/wireframe-admin.webp) |

| Stage | Authentic evidence | Design decision |
|---|---|---|
| Academic wireframes and implementation | [Home wireframe](academic-evidence/wireframe-home.webp) · [Original hero](academic-evidence/original-home-hero.webp) · [Original review form](academic-evidence/original-review-form.webp) | Service-first navigation, bold blue hero and a separate review form. Coursework submitted 8 January 2026. |
| Recovered academic source | `292a251` · [Administrator dashboard](screenshots/admin-dashboard.png) | The source recovered from saved editor history was sanitized and committed. This dashboard shows a later capture of the recovered implementation. |
| Public portfolio baseline | `7ee1a1e` · [Homepage](screenshots/home.png) · [Moderation view](screenshots/admin-review-moderation.png) | The public baseline added portfolio documentation and verified views of the product. |
| Professional redesign | `6c1c843` · [Homepage](screenshots/professional/home.webp) · [Mobile homepage](screenshots/professional/mobile-home.webp) | Reworked responsive presentation and expanded the professional content. |
| Product-led refinement | `a079290` · [Homepage](screenshots/refinement/home.webp) · [Assistant](screenshots/refinement/assistant.webp) | Refined the entry points, project and article content and the guided assistant experience. |
| Editorial edition | `4ea5818` · [Homepage](screenshots/editorial/home.webp) · [Solutions](screenshots/editorial/solutions.webp) | Adopted Inter, restrained typography and nine nominated photographs. |
| Editorial precision | `edeb676` · [Navigation and toolbar comparisons](technical-notes.md#visual-precision-comparisons) | Corrected link styling, menu widths, heading hierarchy and form-control alignment. |

## Current application screenshots

![AI-Solution editorial homepage, captured from the running application](screenshots/portfolio/home.webp)

The gallery was captured from the clean-installed source at `edeb676`. Public copy and records in these demonstrations represent the fictional scenario.

| View | Captures |
|---|---|
| Company and solutions | [Home](screenshots/portfolio/home.webp) · [About](screenshots/portfolio/about.webp) · [Solutions](screenshots/portfolio/solutions.webp) · [Solution details](screenshots/portfolio/service.webp) · [Selector](screenshots/portfolio/service-selection.webp) · [Category filter](screenshots/portfolio/filtered-solutions.webp) |
| Work and information | [Our work](screenshots/portfolio/portfolio.webp) · [Case study](screenshots/portfolio/case-study.webp) · [Insights](screenshots/portfolio/insights.webp) · [Article](screenshots/portfolio/article.webp) · [Gallery](screenshots/portfolio/gallery.webp) · [Lightbox](screenshots/portfolio/lightbox.webp) |
| Discovery and submissions | [Navigation](screenshots/portfolio/navigation.webp) · [Global search](screenshots/portfolio/global-search.webp) · [Assistant](screenshots/portfolio/assistant-response.webp) · [Contact](screenshots/portfolio/contact.webp) · [Reviews](screenshots/portfolio/reviews.webp) · [Published demo review](screenshots/portfolio/published-review.webp) |
| Administration | [Sign-in](screenshots/portfolio/admin-login.webp) · [Dashboard](screenshots/portfolio/dashboard.webp) · [Enquiry list](screenshots/portfolio/enquiry-list.webp) · [Enquiry details](screenshots/portfolio/enquiry-detail.webp) · [Changed status](screenshots/portfolio/enquiry-status.webp) · [Review moderation](screenshots/portfolio/moderation.webp) |
| Mobile | [Home](screenshots/portfolio/mobile-home.webp) · [Navigation](screenshots/portfolio/mobile-navigation.webp) · [Solutions](screenshots/portfolio/mobile-services.webp) · [Our work](screenshots/portfolio/mobile-portfolio.webp) · [Contact](screenshots/portfolio/mobile-contact.webp) |

## Feature recordings

These silent WebM files were recorded from the running application on an isolated database. Open them locally in Chrome or Safari if the GitHub file page offers a download. Each workflow also has a still image.

| Demonstration | Recording and still |
|---|---|
| Submit a synthetic enquiry, open it in the administrator view and update its persisted status | [WebM](demos/enquiry-lifecycle.webm) · [Changed status](screenshots/portfolio/enquiry-status.webp) |
| Submit a synthetic review, approve it and observe it in the public list | [WebM](demos/review-moderation.webm) · [Published review](screenshots/portfolio/published-review.webp) |
| Choose an assistant scenario, view its response and related solution, then reset | [WebM](demos/workplace-assistant.webm) · [Assistant response](screenshots/portfolio/assistant-response.webp) |

## Local publication package

**GitHub description**

End-to-end software product development project covering business analysis, project management, UI/UX design, full-stack Flask development, testing and deployment.

**Suggested topics**

`python`, `flask`, `sqlalchemy`, `javascript`, `full-stack`, `product-development`, `requirements-engineering`, `project-management`, `ui-ux`, `software-testing`

[Repository social preview · 1280 × 640 PNG](screenshots/social-preview.png). The card uses a screenshot of the running application.

### Evidence and permissions

| Material | Review decision |
|---|---|
| Coursework evidence | Selected original WBS, schedule, wireframe and historical screenshots are prepared as individually reviewed exports. Full reports, signed tutorials, student identifiers, original editor history and personal-data screenshots remain private. The original report remains in the academic archive. |
| Screenshots and clips | The latest images and recordings come from an isolated demo with fictional rows and blank sign-in fields. No working credentials or database files accompany them. |
| Photography and illustrations | Nine nominated images have individual source credits and use the Unsplash license. Locally optimized derivatives ship with attribution in the [photo audit](technical-notes.md#editorial-photography-audit). Model and property releases for promotional use remain unverified. The audit distinguishes retained AI-assisted illustrative assets from the nominated photographs. |
| Code and dependencies | Original coursework and subsequent AI-assisted changes are attributed in the README. Existing font and Bootstrap notices remain with their files. The repository does not declare a blanket open-source license for original coursework or third-party artwork. |
| Publication | This package is local and pending owner review of the academic selections and third-party uses. GitHub metadata and public hosting are separate publication steps. |

### Archive inventory

Recovered originals consulted for this package include the requirements specification, all three tutorial records, standalone WBS and schedule document, design documentation and embedded images, methodology and deployment documentation, and the submitted report. The original Flask implementation had already been recovered from saved editor history and preserved in Git. The complete report and the original supporting documents stay private. The [previously selected report excerpts](academic-report-excerpts.pdf) contain six annotated source-page extracts with the original report's historical claims.

The editable Excel workbook and Miro board, an independent historical schema export, the complete original test run log and production hosting records were unavailable. The surviving schedule, wireframes and test tables support the reconstructions. Current database documentation is based on the executable source. The local Git audit checked reachable paths and text blobs with secret patterns, alongside visual review of selected assets. It found no private database paths or matches for the credential patterns checked. Public release remains subject to the owner's review of material rights.
