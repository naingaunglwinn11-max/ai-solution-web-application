# AI-Solution

**End-to-End Product Development & Full-Stack Web Application**

AI-Solution began as a University of Sunderland product development assignment for a fictional technology company. The original brief paired a public site for digital workplace services with a private area for handling enquiries and moderating reviews. The current Editorial Edition runs locally and includes the full Flask source.

![Actual AI-Solution homepage with the Intelligence. Made human. headline and architectural photograph](docs/screenshots/portfolio/home.webp)

[Application gallery](docs/visual-showcase.md) · [Three working demos](docs/visual-showcase.md#feature-recordings) · [Run locally](#run-locally)

## Project overview and my role

I translated the simulated client brief into requirements, work packages and a delivery plan. I designed the wireframes, implemented the public and administrative workflows, evaluated them and documented the local handover for CET333 Product Development, BSc (Hons) Computer Systems Engineering, submitted January 2026. Later AI-assisted work recovered the saved source and refined the interface, content, technical controls and portfolio evidence.

| Project evidence | Scope |
|---|---|
| Delivery plan | Approximately 12 weeks, 200 estimated hours and five submitted phases |
| Business analysis | Nine functional requirements, eight non-functional lines in the specification and five additional wishlist items |
| Stakeholder engagement | Three simulated client meetings covering scope, prototype feedback and handover |
| Applied disciplines | Requirements analysis, project planning, UI/UX design, full-stack development, relational data modeling, testing and deployment documentation |

## What the application does

| Public site | Administration |
|---|---|
| Browse six solutions, ten fictional case studies, eight articles and three illustrative events. Use category filters, site search, related links and a keyboard-accessible gallery viewer. | Sign in to a protected dashboard with counts and status distributions computed from stored data. |
| Send an enquiry with an international dial code or submit a review for moderation. Explore four scripted Workplace Assistant scenarios. | Search and filter enquiries, open records and change their status. Approve, unpublish, reject or delete reviews. |

[Mobile homepage](docs/screenshots/portfolio/mobile-home.webp) · [Case study](docs/screenshots/portfolio/case-study.webp) · [Administrator dashboard](docs/screenshots/portfolio/dashboard.webp)

## From brief to handover

The original hybrid iterative–Agile approach grouped the work into planning, design, development, testing and handover. Prototype review prompted changes to page content, service detail navigation and review moderation. The archive preserves the initial and submitted WBS, four dated schedule screenshots and original wireframes. The linked case study reconstructs the schedule and explains discrepancies in the surviving records.

[WBS, Gantt and editable schedule](docs/project-management.md) · [Requirements and simulated client feedback](docs/requirements.md) · [Design evolution](docs/visual-showcase.md#original-design-and-version-history)

![Three actual homepages showing the original academic submission, professional redesign and current editorial edition](docs/screenshots/homepage-evolution.webp)

## System architecture

```mermaid
flowchart LR
  B["Browser"] --> F["Flask routes"]
  F --> J["Jinja templates"]
  F --> C["Python content catalog"]
  F --> V["Form validation and admin sessions"]
  V --> O["SQLAlchemy models"]
  O --> D["SQLite or configured MySQL"]
```

HTML, CSS and JavaScript handle the responsive interface and scripted assistant. Python, Flask, Jinja and Flask-WTF drive the site and validated forms. The relational tables hold enquiries, reviews, administrators and rate counters. [Architecture, workflows and database diagram](docs/design-and-architecture.md)

## Testing and evaluation

A fresh clone of the application source at `edeb676` installed successfully, initialized its own SQLite database and passed **26 Python tests**. Chrome and Playwright WebKit verified the main browser workflows, 27 detail pages and 73 internal links. Axe found zero violations on 11 scanned routes. Lighthouse measured **95 mobile homepage performance** and **100 accessibility** on the three locally audited pages. [Methods, scores and historical evidence](docs/testing-and-evaluation.md)

## Run locally

Use Python 3.11 or later. From the repository root:

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
flask --app app init-db
flask --app app create-admin local-admin
flask --app app seed-demo
flask --app app run
```

Open [the local website](http://127.0.0.1:5000/) and [administrator sign-in](http://127.0.0.1:5000/admin/login). Choose your own password at the administrator creation prompt. The seed command is optional and adds fictional demonstration rows. Run `python -m unittest -v` to repeat the automated tests. [Environment, migration, MySQL and WSGI instructions](docs/technical-notes.md#configuration-and-deployment)

## Scope and provenance

The company, portfolio examples and current demonstration records are fictional. The Workplace Assistant uses predefined responses, and the application stores enquiries without sending email. This edition was verified locally. Production TLS, uptime, field performance and Firefox remain open verification items. [Photograph credits](docs/technical-notes.md#editorial-photography-audit) · [Publication evidence and permissions](docs/visual-showcase.md#evidence-and-permissions)
