# AI-Solution technical notes

## Request and data flow

Public browser requests render Jinja templates. Flask-WTF validates enquiries, reviews and administrator forms. SQLAlchemy writes them into local SQLite. An approved flag determines which reviews are shown publicly. The dashboard is gated by an authenticated session and accepts search terms and pagination parameters.

## Reproduction walkthrough

Follow the installation and database commands in the README. Submit a fictional enquiry and review through the public forms. Sign in with the local administrator created by `flask --app app create-admin demo-admin`. Search for the enquiry, approve the pending review, then open the public reviews page. Run `python -m unittest -v` for repeatable coverage with disposable SQLite.

The screenshot inputs were blank forms and synthetic state. Archived images were replaced, and production deployment and MySQL remain outside the verified scope.
