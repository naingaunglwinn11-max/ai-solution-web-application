# Design and architecture

The academic design used a public information hierarchy for solutions, work, articles, galleries, reviews and contact. It gave administrators a separate path to work with enquiries and feedback. The current templates retain those journeys and introduce a neutral editorial style, responsive image frames, search, related content and a browser-local assistant. [Original wireframes and design milestones](visual-showcase.md#original-design-and-version-history)

## System context and interaction

```mermaid
flowchart TB
    V["Public visitor"] --> B["Browser"]
    A["Administrator"] --> B
    B -->|"HTTP requests and form posts"| F["Flask routes"]
    F -->|"HTML and local assets"| B
    F --> J["Jinja templates and layout"]
    J --> C["Public content catalog"]
    F --> C
    B --- JS["Native controls and JavaScript interactions"]
    F --> W["Flask-WTF validation, CSRF and Flask sessions"]
    W --> O["SQLAlchemy models"]
    O --> D["SQLite locally or configured MySQL"]
```

| Journey | Request and data flow |
|---|---|
| Browse a solution, project or article | Flask resolves a stable slug from the catalog and renders the corresponding Jinja template. Related entries lead to individual, addressable URLs. Public content and scenario responses are maintained in [content.py](../content.py). |
| Send an enquiry | The visitor uses the form on Contact. The server validates the fields and stores the normalized phone number and message. A signed-in administrator can filter, open and update the enquiry. |
| Submit and moderate a review | A validated submission creates a pending review. Public pages query approved reviews and omit private email addresses. Administrators can approve, unpublish, reject or delete reviews. |
| Sign in and manage records | Werkzeug verifies the password hash. Flask renews the session and protected routes check it. Administrative mutations use POST and CSRF protection. Rate limits use keyed client fingerprints. |
| Explore the Workplace Assistant | Local JavaScript displays one of four authored scenarios, can link to a related service and provides reset. The interaction makes no inference or external service call. |

## Relational schema in the reviewed source

```mermaid
erDiagram
    INQUIRY {
        int id PK
        string name
        string email
        string phone
        string company
        string country
        string job_title
        text message
        string status
        datetime created_at
    }
    REVIEW {
        int id PK
        string name
        string email
        string company
        int rating
        text content
        boolean approved
        boolean rejected
        datetime created_at
    }
    ADMIN {
        int id PK
        string username UK
        string password_hash
        int failed_attempts
        datetime last_failed_at
    }
    RATE_ATTEMPT {
        string key PK
        int count
        datetime started_at
    }
```

These four application tables have independent identifiers and no foreign key constraints. The catalogue has no database tables. Enquiries use `new`, `in-progress` and `resolved` statuses and have a status/date index. Reviews have an approved/rejected/date index and a 1–5 rating constraint for newly created tables; migrated legacy review emails can be null. Administrators have a unique username and use password hashes. Rate-attempt records index the window start for expiry. [Models and routes](../app.py) · [SQLite migration and MySQL setup](technical-notes.md#configuration-and-deployment)

The original report described a planned client-server architecture and mentions database-backed editorial content and Flask-Login. The recovered implementation and its audited data model are the basis for the diagrams above. The report documents a local handover. The professional deployment notes describe production settings and trusted HTTPS proxy behavior, and the testing record lists the configurations actually verified.
