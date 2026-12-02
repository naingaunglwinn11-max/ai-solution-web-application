# ==============================
# Import Required Libraries
# ==============================
from flask import Flask, render_template, request, redirect, url_for, flash, session
from flask_sqlalchemy import SQLAlchemy
from forms.contact_form import ContactForm
from forms.admin_form import AdminLoginForm
from forms.review_form import ReviewForm
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime, date, timedelta
import os
import secrets
import click
from flask_wtf.csrf import CSRFProtect

# ==============================
# Initialize Flask App
# ==============================
app = Flask(__name__)
app.secret_key = os.environ.get("FLASK_SECRET_KEY") or secrets.token_hex(32)
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"
CSRFProtect(app)

# ==============================
# Database Setup
# ==============================
app.config["SQLALCHEMY_DATABASE_URI"] = os.environ.get(
    "DATABASE_URL", "sqlite:///ai_solution.db"
)
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)

# ==============================
# Database Models
# ==============================
class Review(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    company = db.Column(db.String(100))
    rating = db.Column(db.Integer, nullable=False)
    content = db.Column(db.Text, nullable=False)
    approved = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class Inquiry(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(100), nullable=False)
    phone = db.Column(db.String(50))
    company = db.Column(db.String(100))
    country = db.Column(db.String(50))
    job_title = db.Column(db.String(100))
    message = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class Admin(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    failed_attempts = db.Column(db.Integer, default=0)
    last_failed_at = db.Column(db.DateTime, nullable=True)

    def set_password(self, password):
        self.password_hash = generate_password_hash(password, method='pbkdf2:sha256')

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

# ==============================
# Brute-force Protection Config
# ==============================
MAX_FAILED_ATTEMPTS = 5
LOCKOUT_TIME = timedelta(minutes=15)

# ==============================
# Public Pages Routes
# ==============================
@app.route('/')
def home():
    return render_template('home.html')

@app.route('/about')
def about():
    return render_template('about.html')

@app.route('/services')
def services():
    return render_template('services.html')

@app.route('/services/details')
def service_details():
    return render_template('service_details.html')

@app.route('/portfolio')
def portfolio():
    return render_template('portfolio.html')

@app.route('/portfolio/details')
def portfolio_details():
    return render_template('portfolio_details.html')

@app.route('/reviews', methods=['GET', 'POST'])
def reviews():
    form = ReviewForm()

    if form.validate_on_submit():
        review = Review(
            name=form.name.data,
            company=form.company.data,
            rating=int(form.rating.data),
            content=form.content.data,
            approved=False
        )
        db.session.add(review)
        db.session.commit()

        flash("Your review has been submitted and is awaiting approval.", "success")
        return redirect(url_for('reviews'))
    # Show only approved reviews
    approved_reviews = Review.query.filter_by(approved=True).order_by(Review.created_at.desc()).all()
    return render_template('reviews.html', approved_reviews=approved_reviews, form=form)


@app.route('/blog')
def blog():
    return render_template('blog.html')

@app.route('/blog/details')
def blog_details():
    return render_template('blog_details.html')

@app.route('/gallery')
def gallery():
    return render_template('gallery.html')

# ==============================
# Contact Page Route
# ==============================
@app.route('/contact', methods=['GET', 'POST'])
def contact():
    form = ContactForm()
    phone_code_to_country = {code: label.split(' (')[0] for code, label in form.phone_code.choices}

    if form.validate_on_submit():
        inquiry = Inquiry(
            name=form.name.data,
            email=form.email.data,
            phone=form.phone.data,
            company=form.company.data,
            country=form.country.data,
            job_title=form.job_title.data,
            message=form.message.data
        )
        db.session.add(inquiry)
        db.session.commit()
        flash("Your inquiry has been sent successfully!", "success")
        return redirect(url_for('contact'))

    return render_template('contact.html', form=form, phone_code_to_country=phone_code_to_country)

# ==============================
# Admin Routes
# ==============================
@app.route('/admin/login', methods=['GET', 'POST'])
def admin_login():
    form = AdminLoginForm()
    if form.validate_on_submit():
        admin = Admin.query.filter_by(username=form.username.data).first()
        if admin:
            # Lockout check
            if admin.failed_attempts >= MAX_FAILED_ATTEMPTS:
                if admin.last_failed_at and (datetime.utcnow() - admin.last_failed_at) < LOCKOUT_TIME:
                    flash("Account locked. Try later.", "danger")
                    return redirect(url_for('admin_login'))
                else:
                    admin.failed_attempts = 0
                    admin.last_failed_at = None
                    db.session.commit()

            if admin.check_password(form.password.data):
                admin.failed_attempts = 0
                admin.last_failed_at = None
                db.session.commit()
                session.clear()
                session['admin_logged_in'] = True
                session.permanent = True
                flash("Logged in successfully!", "success")
                return redirect(url_for('admin_dashboard'))
            else:
                admin.failed_attempts += 1
                admin.last_failed_at = datetime.utcnow()
                db.session.commit()
                flash("Invalid username or password", "danger")
        else:
            flash("Invalid username or password", "danger")
    return render_template('admin_login.html', form=form)

@app.route('/admin/dashboard')
def admin_dashboard():
    if not session.get('admin_logged_in'):
        flash("Please log in first.", "warning")
        return redirect(url_for('admin_login'))

    # ================= Inquiries Pagination & Search =================
    today = date.today()
    total = Inquiry.query.count()
    new_today = Inquiry.query.filter(
        db.func.date(Inquiry.created_at) == today
    ).count()
    search = request.args.get('search', '').strip()
    page = request.args.get('page', 1, type=int)
    per_page = 5

    query = Inquiry.query
    if search:
        pattern = f"%{search}%"
        query = query.filter(
            db.or_(
                Inquiry.name.ilike(pattern),
                Inquiry.email.ilike(pattern),
                Inquiry.company.ilike(pattern),
                Inquiry.country.ilike(pattern),
                Inquiry.message.ilike(pattern),
                db.cast(Inquiry.created_at, db.String).ilike(pattern)
            )
        )

    inquiries = query.order_by(Inquiry.id.desc()).paginate(page=page, per_page=per_page, error_out=False)

    # ================= Reviews =================
    reviews = Review.query.order_by(Review.created_at.desc()).all()
    total_reviews = len(reviews)
    approved_reviews = [r for r in reviews if r.approved]
    unapproved_reviews = [r for r in reviews if not r.approved]

    return render_template(
    'admin_dashboard.html',
    inquiries=inquiries,
    reviews=reviews,
    approved_reviews=approved_reviews,
    unapproved_reviews=unapproved_reviews,
    total_reviews=total_reviews,
    total=total,
    new_today=new_today
)


@app.route('/admin/approve_review/<int:review_id>', methods=['POST'])
def approve_review(review_id):
    if not session.get('admin_logged_in'):
        flash("Please log in first.", "warning")
        return redirect(url_for('admin_login'))

    review = db.get_or_404(Review, review_id)
    review.approved = True
    db.session.commit()
    flash(f"Review from {review.name} approved!", "success")
    return redirect(url_for('admin_dashboard'))

@app.route('/admin/delete_review/<int:review_id>', methods=['POST'])
def delete_review(review_id):
    if not session.get('admin_logged_in'):
        flash("Please log in first.", "warning")
        return redirect(url_for('admin_login'))

    review = db.get_or_404(Review, review_id)
    db.session.delete(review)
    db.session.commit()
    flash(f"Review from {review.name} deleted!", "success")
    return redirect(url_for('admin_dashboard'))

@app.route('/admin/delete_inquiry/<int:inquiry_id>', methods=['POST'])
def delete_inquiry(inquiry_id):
    if not session.get('admin_logged_in'):
        flash("Please log in first.", "warning")
        return redirect(url_for('admin_login'))

    inquiry = db.get_or_404(Inquiry, inquiry_id)
    db.session.delete(inquiry)
    db.session.commit()
    flash("Inquiry deleted successfully!", "success")
    return redirect(url_for('admin_dashboard'))

@app.post('/admin/logout')
def admin_logout():
    session.clear()
    flash("You have been logged out successfully!", "info")
    return redirect(url_for('admin_login'))

@app.cli.command("init-db")
def init_db():
    """Create the local database tables."""
    db.create_all()


@app.cli.command("create-admin")
@click.argument("username")
@click.password_option(confirmation_prompt=True)
def create_admin(username, password):
    """Create an administrator with a locally chosen password."""
    if len(password) < 12:
        raise click.ClickException("Use a password with at least 12 characters.")
    if Admin.query.filter_by(username=username).first():
        raise click.ClickException("An administrator with that username already exists.")
    admin = Admin(username=username)
    admin.set_password(password)
    db.session.add(admin)
    db.session.commit()


if __name__ == "__main__":
    with app.app_context():
        db.create_all()
    app.run(host="127.0.0.1")
