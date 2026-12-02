# AI-Solution Corporate Web Application

AI-Solution is a University of Sunderland Product Development project for a fictional technology consultancy. The Flask application presents service and portfolio pages, accepts enquiries and reviews, and provides a dashboard for managing enquiries and moderating reviews.

## Recovered implementation

The surviving application was recovered from the original project's VS Code file history. The recovered portfolio copy uses the recovered Flask routes, SQLAlchemy models, WTForms, Jinja templates and CSS. Archived graphics were unavailable, so local placeholders replace the image references. Original administrator defaults and review debug output were removed. Administrator credentials now use an interactive setup command.

```text
Public pages and admin dashboard
               |
        Flask and WTForms
               |
           SQLAlchemy
               |
             SQLite
```

## Run locally

From the repository root:

```sh
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
flask --app app init-db
flask --app app create-admin demo-admin
python app.py
```

Use the local loopback address printed by Flask and fictional form data. The default SQLite file is created under the ignored instance directory. The recovered source uses SQLite. A MySQL deployment and browser-based responsive checks are outside this validation.

Run `python -m unittest -v` to run the included smoke tests against an in-memory database.

## Verified functionality

Six Flask test-client tests passed on Python 3.10.13, Flask 3.1.2 and disposable in-memory SQLite. They cover:

- Rendering 12 routes, including the homepage, project pages, review form, contact form and administrator login.
- Saving a fictional enquiry and running the administrator search and deletion workflow.
- Keeping a submitted review hidden until approval and removing an approved review.
- Creating a local administrator, signing in and out, and redirecting unsigned users to login.
- Rejecting a form submission without a CSRF token.

This is a local coursework prototype. The app was verified with SQLite and synthetic inputs. The original images are replaced with a local placeholder.

## Screenshots

The recovered edition running on a local server with an in-memory database.

![AI-Solution homepage](docs/screenshots/home.png)

![AI-Solution contact form](docs/screenshots/contact.png)

The administrator views below were captured in a disposable SQLite session with one fictional enquiry and one fictional pending review.

![Administrator enquiry dashboard with a fictional enquiry](docs/screenshots/admin-dashboard.png)

![Administrator review moderation with a fictional pending review](docs/screenshots/admin-review-moderation.png)

## Technical walkthrough

![Architecture and verification diagram](docs/architecture.png)

[Read the implementation and verification notes](docs/technical-notes.md).

## Academic portfolio excerpts

The [selected original portfolio pages](docs/academic-report-excerpts.pdf) cover requirements, methodology, system design and historical evaluation. The verification above describes the recovered local Flask edition.
