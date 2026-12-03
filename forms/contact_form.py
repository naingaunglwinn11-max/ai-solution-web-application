from flask_wtf import FlaskForm
from wtforms import SelectField, StringField, TextAreaField
from wtforms.validators import DataRequired, Email, Length, Optional, Regexp

COUNTRIES = {
    "Myanmar": "+95", "United Kingdom": "+44", "United States": "+1",
    "Australia": "+61", "Canada": "+1", "France": "+33", "Germany": "+49",
    "India": "+91", "Japan": "+81", "Singapore": "+65", "Thailand": "+66",
}
DIAL_CODES = sorted(set(COUNTRIES.values()))


class ContactForm(FlaskForm):
    name = StringField("Full name", validators=[DataRequired(), Length(max=100)])
    email = StringField("Email", validators=[DataRequired(), Length(max=100), Email()], render_kw={"autocomplete": "email", "inputmode": "email"})
    phone_code = SelectField("Dial code", choices=[(code, code) for code in DIAL_CODES], validators=[DataRequired()])
    phone = StringField("Phone number", validators=[
        DataRequired(), Length(max=30),
        Regexp(r"^[0-9 ()-]+$", message="Use digits, spaces, brackets or hyphens."),
    ], render_kw={"inputmode": "tel", "autocomplete": "tel-national"})
    company = StringField("Company", validators=[Optional(), Length(max=100)])
    country = SelectField("Country", choices=[("", "Choose a country"), *((name, name) for name in COUNTRIES)],
                          validators=[DataRequired()])
    job_title = StringField("Job title", validators=[Optional(), Length(max=100)])
    message = TextAreaField("Enquiry", validators=[DataRequired(), Length(min=5, max=2000)])
