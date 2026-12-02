# AI-Solution Corporate Web Application

AI-Solution is a University of Sunderland Product Development project for a fictional technology consultancy. The project documents a public site for presenting services and project work, alongside an administrative workflow for handling enquiries and moderating reviews.

## Architecture

The academic portfolio describes a Flask application with a server-rendered HTML, CSS, JavaScript and Bootstrap interface, a SQLAlchemy data layer and MySQL persistence. The public side covers services, portfolio entries, blog content, gallery content and contact forms. The admin side covers authenticated access, enquiry management and review moderation. The design also describes search, pagination and responsive layouts.

```text
Public pages and admin interface
               |
          Flask routes
               |
           SQLAlchemy
               |
              MySQL
```

## Verification and status

The academic testing and evaluation materials describe manual browser, form and database checks. The original runnable source and its database setup scripts were unavailable during the portfolio review, so the application, its accessibility, and its access controls were not independently rerun. This repository is a report-based case study.

A future source review should confirm fresh database initialization, validation and authorization on every administrative action, and the behavior of search and pagination across empty and populated datasets.
