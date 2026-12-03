"""AI-Solution Flask application and WSGI entry point."""
import hashlib
import hmac
import os
import re
import secrets
import sqlite3
from datetime import datetime, timedelta
from functools import wraps
from pathlib import Path
from urllib.parse import urlsplit
from xml.sax.saxutils import escape

import click
from flask import Flask, Response, abort, flash, redirect, render_template, request, session, url_for
from flask_sqlalchemy import SQLAlchemy
from flask_wtf.csrf import CSRFError, CSRFProtect
from sqlalchemy import func, inspect, text
from werkzeug.middleware.proxy_fix import ProxyFix
from werkzeug.security import check_password_hash, generate_password_hash

from content import APPROACH, ARTICLES, CATALOG, EVENTS, INDUSTRIES, PROJECTS, SCENARIOS, SERVICES
from photography import ATRIUM_COMPACT, ATRIUM_WIDE, OFFICE, WORKPLACE
from forms.admin_form import AdminLoginForm
from forms.contact_form import COUNTRIES, ContactForm
from forms.review_form import ReviewForm

app = Flask(__name__)
production = os.getenv("APP_MODE") == "production"
secret = os.getenv("FLASK_SECRET_KEY")
if production and (not secret or len(secret) < 32):
    raise RuntimeError("Production requires a unique FLASK_SECRET_KEY of at least 32 characters.")
base_url = os.getenv("PUBLIC_BASE_URL", "").rstrip("/")
if base_url:
    parts = urlsplit(base_url)
    if parts.scheme != "https" or not parts.hostname or parts.path or parts.query or parts.fragment or parts.username:
        raise RuntimeError("PUBLIC_BASE_URL must be an HTTPS site origin.")
app.config.update(
    SECRET_KEY=secret or secrets.token_hex(32),
    SESSION_COOKIE_SECURE=production,
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SAMESITE="Lax",
    PERMANENT_SESSION_LIFETIME=timedelta(minutes=30),
    MAX_CONTENT_LENGTH=32768,
    SQLALCHEMY_DATABASE_URI=os.getenv("DATABASE_URL", "sqlite:///ai_solution.db"),
    SQLALCHEMY_TRACK_MODIFICATIONS=False,
    SQLALCHEMY_ENGINE_OPTIONS={"pool_pre_ping": True},
)
if production and os.getenv("TRUST_PROXY") == "1":
    app.wsgi_app = ProxyFix(app.wsgi_app, x_proto=1, x_for=1)
db = SQLAlchemy(app)
CSRFProtect(app)
STATUSES = {"new": "New", "in-progress": "In progress", "resolved": "Resolved"}
SECTION_NAMES = {"services": "Solutions", "portfolio": "Our work", "blog": "Insights", "events": "Gallery"}
PUBLIC_ENDPOINTS = ("home", "about", "services", "portfolio", "blog", "gallery", "reviews", "contact", "privacy")
DUMMY_HASH = generate_password_hash(secrets.token_urlsafe())
PAGE_DESCRIPTIONS = {
    "home": "Explore employee virtual assistance, workflow automation and rapid prototyping in this fictional technology consultancy.",
    "about": "Read the fictional Sunderland consultancy’s mission and approach to responsible digital workplace technology.",
    "gallery": "See illustrative project highlights, the employee assistant concept and example workshops.",
    "contact": "Try the AI-Solution demo enquiry form using fictional details.",
    "reviews": "Read administrator-approved demo feedback or submit a rating for moderation.",
    "search": "Find published solutions, case studies and articles in the AI-Solution demonstration.",
    "privacy": "Learn how demonstration enquiries and reviews are stored and displayed.",
}


class Review(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(150))
    company = db.Column(db.String(100))
    rating = db.Column(db.Integer, nullable=False)
    content = db.Column(db.Text, nullable=False)
    approved = db.Column(db.Boolean, nullable=False, default=False)
    rejected = db.Column(db.Boolean, nullable=False, default=False, server_default="0")
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    __table_args__ = (
        db.CheckConstraint("rating BETWEEN 1 AND 5", name="ck_review_rating"),
        db.Index("ix_review_moderation_date", "approved", "rejected", "created_at"),
    )

    @property
    def status(self):
        return "Approved" if self.approved else "Rejected" if self.rejected else "Pending"


class Inquiry(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(100), nullable=False)
    phone = db.Column(db.String(50))
    company = db.Column(db.String(100))
    country = db.Column(db.String(50))
    job_title = db.Column(db.String(100))
    message = db.Column(db.Text, nullable=False)
    status = db.Column(db.String(20), nullable=False, default="new", server_default="new")
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    __table_args__ = (
        db.CheckConstraint("status IN ('new', 'in-progress', 'resolved')", name="ck_inquiry_status"),
        db.Index("ix_inquiry_status_date", "status", "created_at"),
    )


class Admin(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    failed_attempts = db.Column(db.Integer, default=0)
    last_failed_at = db.Column(db.DateTime)

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)


class RateAttempt(db.Model):
    key = db.Column(db.String(64), primary_key=True)
    count = db.Column(db.Integer, nullable=False)
    started_at = db.Column(db.DateTime, nullable=False, index=True)


def throttled(scope, limit, minutes):
    """Count requests in a fixed window without storing the client address."""
    fingerprint = f"{scope}:{request.remote_addr or 'local'}".encode()
    key = hmac.new(app.secret_key.encode(), fingerprint, hashlib.sha256).hexdigest()
    now = datetime.utcnow()
    cutoff = now - timedelta(minutes=minutes)
    # The unique key and atomic update keep concurrent requests on one counter.
    from sqlalchemy.dialects.mysql import insert as mysql_insert
    from sqlalchemy.dialects.sqlite import insert as sqlite_insert

    dialect = db.engine.dialect.name
    table = RateAttempt.__table__
    values = {"key": key, "count": 1, "started_at": now}
    if dialect == "mysql":
        stmt = mysql_insert(table).values(**values).on_duplicate_key_update(
            count=db.case((table.c.started_at < cutoff, 1), else_=table.c.count + 1),
            started_at=db.case((table.c.started_at < cutoff, now), else_=table.c.started_at),
        )
    else:
        stmt = sqlite_insert(table).values(**values).on_conflict_do_update(index_elements=[table.c.key], set_={
            "count": db.case((table.c.started_at < cutoff, 1), else_=table.c.count + 1),
            "started_at": db.case((table.c.started_at < cutoff, now), else_=table.c.started_at),
        })
    db.session.execute(stmt)
    count = db.session.scalar(db.select(table.c.count).where(table.c.key == key))
    db.session.commit()
    return count > limit


def admin_required(view):
    @wraps(view)
    def protected(*args, **kwargs):
        if not session.get("admin_logged_in"):
            flash("Sign in to open the administrator workspace.", "info")
            return redirect(url_for("admin_login"))
        return view(*args, **kwargs)
    return protected


@app.after_request
def response_headers(response):
    response.headers.update({
        "X-Content-Type-Options": "nosniff",
        "Referrer-Policy": "strict-origin-when-cross-origin",
        "X-Frame-Options": "DENY",
        "Permissions-Policy": "camera=(), microphone=(), geolocation=()",
        "Content-Security-Policy": "default-src 'self'; object-src 'none'; frame-ancestors 'none'; base-uri 'self'; form-action 'self'",
    })
    private = request.path.startswith("/admin") or request.path in ("/contact", "/reviews")
    if private:
        response.headers["Cache-Control"] = "no-store"
    if private or not (production and base_url):
        response.headers["X-Robots-Tag"] = "noindex, nofollow"
    if production and request.is_secure:
        response.headers["Strict-Transport-Security"] = "max-age=31536000"
    return response


@app.context_processor
def site_metadata():
    return {"canonical": base_url + request.path if production and base_url and not request.path.startswith("/admin") else "",
            "public_origin": base_url, "section_names": SECTION_NAMES, "inquiry_statuses": STATUSES,
            "catalog": CATALOG, "industries": INDUSTRIES, "approach": APPROACH, "scenarios": SCENARIOS,
            "portfolio_categories": sorted({entry.category for entry in PROJECTS}),
            "article_categories": sorted({entry.category for entry in ARTICLES}),
            "meta_description": PAGE_DESCRIPTIONS.get(request.endpoint, "AI-Solution academic website demonstration."),
            "detail_routes": {"services": "service_detail", "portfolio": "portfolio_detail",
                              "blog": "blog_detail", "events": "event_detail"}}


def records(bucket, query="", category=""):
    return [item for item in CATALOG[bucket]
            if (not category or item.category == category)
            and query.casefold() in " ".join((item.title, item.category, item.summary, *(copy for _, copy in item.sections))).casefold()]


def selected(bucket, slug):
    return next((item for item in CATALOG[bucket] if item.slug == slug), None) or abort(404)


@app.get("/")
def home():
    sample = db.session.scalars(db.select(Review).where(Review.approved.is_(True))
                                .order_by(Review.created_at.desc()).limit(2)).all()
    return render_template("home.html", services=SERVICES, projects=PROJECTS[:2], articles=ARTICLES[:2],
                           reviews=sample, atrium=ATRIUM_WIDE, atrium_compact=ATRIUM_COMPACT)


@app.get("/about")
def about():
    return render_template("about.html", office=OFFICE, workplace=WORKPLACE)


@app.get("/privacy")
def privacy():
    return render_template("privacy.html")


def listing(bucket, summary, page_size):
    category = request.args.get("category", "")[:60]
    query = request.args.get("q", "").strip()[:100]
    complete = records(bucket, query, category)
    page_count = max(1, (len(complete) + page_size - 1) // page_size)
    page = min(max(request.args.get("page", 1, type=int), 1), page_count)
    start = (page - 1) * page_size
    return render_template("listing.html", bucket=bucket, title=SECTION_NAMES[bucket], description=summary,
                           items=complete[start:start + page_size], query=query, category=category,
                           categories=sorted({item.category for item in CATALOG[bucket]}),
                           page=page, page_count=page_count, count=len(complete),
                           featured=ARTICLES[0] if bucket == "blog" and not query and not category and page == 1 else None)


@app.get("/services")
def services():
    return listing("services", "Tools for employee support, shared work and responsible adoption.", 6)


@app.get("/portfolio")
def portfolio():
    return listing("portfolio", "Fictional case studies showing how we would approach common workplace problems.", 6)


@app.get("/blog")
def blog():
    return listing("blog", "Notes on automation, employee experience and building reliable software.", 3)


@app.get("/gallery")
def gallery():
    return render_template("gallery.html", projects=PROJECTS, events=EVENTS)


def detail_page(bucket, slug):
    item = selected(bucket, slug)
    related = [other for other in CATALOG[bucket] if other.slug != slug]
    related.sort(key=lambda other: other.category != item.category)
    service = selected("services", item.service) if item.service else None
    projects = [project for project in PROJECTS if project.service == slug] if bucket == "services" else []
    return render_template("detail.html", bucket=bucket, item=item, related=related[:2],
                           service=service, projects=projects)


@app.get("/services/<slug>")
def service_detail(slug):
    return detail_page("services", slug)


@app.get("/portfolio/<slug>")
def portfolio_detail(slug):
    return detail_page("portfolio", slug)


@app.get("/blog/<slug>")
def blog_detail(slug):
    return detail_page("blog", slug)


@app.get("/events/<slug>")
def event_detail(slug):
    return detail_page("events", slug)


@app.get("/services/details")
def service_details():
    return redirect(url_for("service_detail", slug=SERVICES[0].slug), 301)


@app.get("/portfolio/details")
def portfolio_details():
    return redirect(url_for("portfolio_detail", slug=PROJECTS[0].slug), 301)


@app.get("/blog/details")
def blog_details():
    return redirect(url_for("blog_detail", slug=ARTICLES[0].slug), 301)


@app.get("/projects/ai-workflow-automation")
def legacy_gallery_project():
    return portfolio_details()


@app.get("/search")
def search():
    query = request.args.get("q", "").strip()[:100]
    results = [(bucket, item) for bucket in CATALOG
               for item in records(bucket, query)] if query else []
    if request.args.get("view") == "overlay":
        return render_template("search_results.html", query=query, results=results[:9], overlay=True)
    return render_template("search.html", query=query, results=results)


@app.route("/contact", methods=["GET", "POST"])
def contact():
    form = ContactForm()
    context = request.args.get("service", "")
    service = next((item for item in SERVICES if item.slug == context), None)
    if form.validate_on_submit():
        digits = re.sub(r"\D", "", form.phone.data).lstrip("0")
        phone = form.phone_code.data + digits
        if not (7 <= len(phone) - 1 <= 15):
            form.phone.errors.append("Enter a complete national number without the country prefix.")
        elif form.phone_code.data != COUNTRIES[form.country.data]:
            form.phone_code.errors.append("Choose the dial code for the selected country.")
        else:
            if throttled("enquiry", 8, 10):
                return render_template("error.html", code=429, description="Please wait before sending another enquiry."), 429
            db.session.add(Inquiry(name=form.name.data.strip(), email=form.email.data.strip(), phone=phone,
                                   company=(form.company.data or "").strip(), country=form.country.data,
                                   job_title=(form.job_title.data or "").strip(), message=form.message.data.strip()))
            db.session.commit()
            flash("Your enquiry was saved for the demo administrator.", "success")
            return redirect(url_for("contact"), 303)
    return render_template("contact.html", form=form, service=service, country_dial=COUNTRIES), 422 if request.method == "POST" else 200


@app.route("/reviews", methods=["GET", "POST"])
def reviews():
    form = ReviewForm()
    if form.validate_on_submit():
        if throttled("review", 6, 10):
            return render_template("error.html", code=429, description="Please wait before sending another review."), 429
        db.session.add(Review(name=form.name.data.strip(), email=form.email.data.strip(),
                              company=(form.company.data or "").strip(), rating=int(form.rating.data),
                              content=form.content.data.strip(), approved=False))
        db.session.commit()
        flash("Your review is pending moderation.", "success")
        return redirect(url_for("reviews"), 303)
    approved = Review.approved.is_(True)
    page = db.paginate(db.select(Review).where(approved).order_by(Review.created_at.desc(), Review.id.desc()),
                       page=requested_page(), per_page=9, error_out=False)
    rating = db.session.scalar(db.select(func.avg(Review.rating)).where(approved))
    return render_template("reviews.html", reviews=page.items, form=form, pagination=page,
                           average_rating=rating), 422 if request.method == "POST" else 200


@app.route("/admin/login", methods=["GET", "POST"])
def admin_login():
    form = AdminLoginForm()
    if form.validate_on_submit():
        if throttled("login", 8, 15):
            flash("Sign-in is temporarily limited. Try again in a few minutes.", "error")
            return render_template("admin_login.html", form=form), 429
        admin = db.session.scalar(db.select(Admin).where(Admin.username == form.username.data.strip()))
        valid = check_password_hash(admin.password_hash if admin else DUMMY_HASH, form.password.data)
        if admin and valid:
            session.clear()
            session.permanent = True
            session["admin_logged_in"] = True
            return redirect(url_for("admin_dashboard"), 303)
        flash("Unable to sign in with those credentials.", "error")
    return render_template("admin_login.html", form=form)


@app.post("/admin/logout")
@admin_required
def admin_logout():
    session.clear()
    flash("You have signed out.", "success")
    return redirect(url_for("admin_login"), 303)


def requested_page():
    return min(2_147_483_647, max(1, request.args.get("page", 1, type=int)))


def count(model, *conditions):
    return db.session.scalar(db.select(db.func.count()).select_from(model).where(*conditions))


def inquiry_query():
    query = request.args.get("search", "").strip()[:100]
    status = request.args.get("status", "")
    date_value = request.args.get("date", "")
    stmt = db.select(Inquiry)
    if query:
        stmt = stmt.where(db.or_(*(col.icontains(query, autoescape=True)
                                   for col in (Inquiry.name, Inquiry.email, Inquiry.company, Inquiry.country, Inquiry.message))))
    if status in STATUSES:
        stmt = stmt.where(Inquiry.status == status)
    if date_value:
        try:
            start = datetime.strptime(date_value, "%Y-%m-%d")
            end = start + timedelta(days=1)
        except (ValueError, OverflowError):
            date_value = ""
        else:
            stmt = stmt.where(Inquiry.created_at >= start, Inquiry.created_at < end)
    return stmt.order_by(Inquiry.created_at.desc(), Inquiry.id.desc()), {"search": query, "status": status, "date": date_value}


@app.get("/admin/dashboard")
@admin_required
def admin_dashboard():
    now = datetime.utcnow()
    midnight = now.replace(hour=0, minute=0, second=0, microsecond=0)
    metrics = {
        "Total enquiries": count(Inquiry), "New today (UTC)": count(Inquiry, Inquiry.created_at >= midnight),
        "Unresolved": count(Inquiry, Inquiry.status != "resolved"),
        "Pending reviews": count(Review, Review.approved.is_(False), Review.rejected.is_(False)),
        "Approved reviews": count(Review, Review.approved.is_(True)),
    }
    statement, filters = inquiry_query()
    enquiries = db.paginate(statement, page=requested_page(), per_page=5, error_out=False)
    pending = db.session.scalars(db.select(Review).where(Review.approved.is_(False), Review.rejected.is_(False))
                                 .order_by(Review.created_at.desc()).limit(5)).all()
    status_counts = dict(db.session.execute(
        db.select(Inquiry.status, func.count()).group_by(Inquiry.status)).all())
    distributions = (
        ("Enquiries by status", [(label, status_counts.get(key, 0)) for key, label in STATUSES.items()]),
        ("Review moderation", [("Pending", metrics["Pending reviews"]), ("Approved", metrics["Approved reviews"]),
                               ("Rejected", count(Review, Review.rejected.is_(True)))]),
    )
    return render_template("admin_dashboard.html", metrics=metrics, pagination=enquiries, distributions=distributions,
                           enquiries=enquiries.items, pending=pending, filters=filters)


@app.get("/admin/enquiries/<int:record_id>")
@admin_required
def enquiry_detail(record_id):
    return render_template("admin_detail.html", record=db.get_or_404(Inquiry, record_id), kind="enquiry")


@app.post("/admin/enquiries/<int:record_id>/status")
@admin_required
def update_enquiry(record_id):
    status = request.form.get("status")
    if status not in STATUSES:
        abort(400)
    record = db.get_or_404(Inquiry, record_id)
    record.status = status
    db.session.commit()
    flash("Enquiry status updated.", "success")
    return redirect(url_for("enquiry_detail", record_id=record.id), 303)


@app.post("/admin/delete_inquiry/<int:inquiry_id>")
@admin_required
def delete_inquiry(inquiry_id):
    return remove_record(Inquiry, inquiry_id, "Enquiry", "admin_dashboard")


@app.get("/admin/reviews")
@admin_required
def admin_reviews():
    status = request.args.get("status", "")
    stmt = db.select(Review)
    if status == "pending":
        stmt = stmt.where(Review.approved.is_(False), Review.rejected.is_(False))
    elif status == "approved":
        stmt = stmt.where(Review.approved.is_(True))
    elif status == "rejected":
        stmt = stmt.where(Review.rejected.is_(True))
    page = db.paginate(stmt.order_by(Review.created_at.desc(), Review.id.desc()),
                       page=requested_page(), per_page=10, error_out=False)
    return render_template("admin_reviews.html", reviews=page.items, status=status, pagination=page)


@app.get("/admin/reviews/<int:record_id>")
@admin_required
def review_detail(record_id):
    return render_template("admin_detail.html", record=db.get_or_404(Review, record_id), kind="review")


def moderate(review_id, approved, rejected, message):
    record = db.get_or_404(Review, review_id)
    record.approved, record.rejected = approved, rejected
    db.session.commit()
    flash(message, "success")
    return redirect(url_for("review_detail", record_id=review_id), 303)


@app.post("/admin/approve_review/<int:review_id>")
@admin_required
def approve_review(review_id):
    return moderate(review_id, True, False, "Review approved and published.")


@app.post("/admin/reviews/<int:review_id>/reject")
@admin_required
def reject_review(review_id):
    return moderate(review_id, False, True, "Review rejected and hidden from the public page.")


@app.post("/admin/reviews/<int:review_id>/unpublish")
@admin_required
def unpublish_review(review_id):
    return moderate(review_id, False, False, "Review unpublished and returned to pending.")


def remove_record(model, record_id, label, endpoint):
    record = db.get_or_404(model, record_id)
    if request.form.get("confirm") != "yes":
        abort(400)
    db.session.delete(record)
    db.session.commit()
    flash(f"{label} deleted.", "success")
    return redirect(url_for(endpoint), 303)


@app.post("/admin/delete_review/<int:review_id>")
@admin_required
def delete_review(review_id):
    return remove_record(Review, review_id, "Review", "admin_reviews")


@app.get("/favicon.ico")
def favicon():
    return redirect(url_for("static", filename="images/editorial-favicon.svg"), 301)


@app.get("/robots.txt")
def robots():
    if not (production and base_url):
        return Response("User-agent: *\nDisallow: /\n", mimetype="text/plain")
    return Response(f"User-agent: *\nDisallow: /admin\nDisallow: /search\nSitemap: {base_url}/sitemap.xml\n", mimetype="text/plain")


@app.get("/sitemap.xml")
def sitemap():
    if not (production and base_url):
        abort(404)
    urls = [url_for(endpoint) for endpoint in PUBLIC_ENDPOINTS if endpoint not in ("contact", "reviews")]
    for bucket, endpoint in (("services", "service_detail"), ("portfolio", "portfolio_detail"),
                             ("blog", "blog_detail"), ("events", "event_detail")):
        urls.extend(url_for(endpoint, slug=item.slug) for item in CATALOG[bucket])
    entries = "".join(f"<url><loc>{escape(base_url + path)}</loc></url>" for path in urls)
    return Response(f'<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{entries}</urlset>',
                    mimetype="application/xml")


@app.errorhandler(CSRFError)
def invalid_form(_error):
    return render_template("error.html", code=400, description="This form expired or could not be verified. Return to the form and try again."), 400


@app.errorhandler(400)
@app.errorhandler(404)
@app.errorhandler(413)
@app.errorhandler(500)
def error_page(error):
    messages = {400: "This request could not be processed.", 404: "We couldn’t find that page.",
                413: "The submission is too large.", 500: "Something went wrong. Please try again later."}
    if error.code == 500:
        db.session.rollback()
    return render_template("error.html", code=error.code, description=messages[error.code]), error.code


@app.cli.command("init-db")
def init_db():
    """Create tables for a fresh installation."""
    db.create_all()
    click.echo("Database tables are ready.")


@app.cli.command("upgrade-db")
@click.option("--mysql-backup-confirmed", is_flag=True, help="Confirm a recoverable MySQL backup was taken.")
def upgrade_db(mysql_backup_confirmed):
    """Move a recovered database to the professional schema without rewriting records."""
    engine = db.engine
    inspector = inspect(engine)
    additions = {
        "inquiry": {"status": "VARCHAR(20) NOT NULL DEFAULT 'new'"},
        "review": {"email": "VARCHAR(150)", "rejected": "BOOLEAN NOT NULL DEFAULT 0"},
    }
    tables = set(inspector.get_table_names())
    missing = [(table, column, sql) for table, fields in additions.items() if table in tables
               for column, sql in fields.items() if column not in {c["name"] for c in inspector.get_columns(table)}]
    if missing:
        if engine.dialect.name == "sqlite" and engine.url.database != ":memory:":
            path = Path(engine.url.database)
            backup = path.with_name(f"{path.name}.{datetime.utcnow():%Y%m%dT%H%M%S%f}.bak")
            try:
                with sqlite3.connect(path) as source, sqlite3.connect(backup) as target:
                    source.backup(target)
            except sqlite3.Error as error:
                raise click.ClickException("Could not make the SQLite backup.") from error
            click.echo(f"SQLite backup created at {backup}")
        elif engine.dialect.name == "mysql" and not mysql_backup_confirmed:
            raise click.ClickException("Back up MySQL and repeat with --mysql-backup-confirmed.")
        with engine.begin() as connection:
            for table, column, definition in missing:
                connection.execute(text(f"ALTER TABLE {table} ADD COLUMN {column} {definition}"))
    db.create_all()
    for table in (Inquiry.__table__, Review.__table__):
        for index in table.indexes:
            index.create(engine, checkfirst=True)
    click.echo("Professional schema is ready.")


@app.cli.command("create-admin")
@click.argument("username")
@click.password_option(confirmation_prompt=True)
def create_admin(username, password):
    """Create a local administrator with a prompted password."""
    username = username.strip()
    if not 3 <= len(username) <= 50 or len(password) < 12:
        raise click.ClickException("Use a 3–50 character username and at least 12 characters for the password.")
    if db.session.scalar(db.select(Admin).where(Admin.username == username)):
        raise click.ClickException("That username is already in use.")
    admin = Admin(username=username)
    admin.set_password(password)
    db.session.add(admin)
    db.session.commit()
    click.echo("Administrator created.")


@app.cli.command("purge-rate-counters")
def purge_rate_counters():
    """Remove expired IP fingerprints as a separate maintenance operation."""
    cutoff = datetime.utcnow() - timedelta(days=1)
    result = db.session.execute(db.delete(RateAttempt).where(RateAttempt.started_at < cutoff))
    db.session.commit()
    click.echo(f"Removed {result.rowcount} expired counters.")


@app.cli.command("seed-demo")
def seed_demo():
    """Insert synthetic fixtures for a non-production portfolio review."""
    if production:
        raise click.ClickException("Demo fixtures are available only outside production.")
    marker = "portfolio-demo@example.com"
    if count(Inquiry, Inquiry.email == marker) or count(Review, Review.email == marker):
        click.echo("Demo records already exist.")
        return
    db.session.add_all([
        Inquiry(name="Demo Enquirer", email=marker, phone="+447700900123", company="Example Workplace",
                country="United Kingdom", job_title="Operations lead", message="Fictional enquiry about routing staff requests."),
        Review(name="Demo Reviewer", email=marker, company="Fictional example", rating=5,
               content="Demo feedback about a clear handoff from the example assistant.", approved=True),
        Review(name="Demo Pending Reviewer", email=marker, company="Fictional example", rating=4,
               content="Synthetic review for testing the approval workflow.", approved=False),
    ])
    db.session.commit()
    click.echo("Fictional enquiry and reviews are ready.")


if __name__ == "__main__":
    with app.app_context():
        db.create_all()
    app.run(host="127.0.0.1")
