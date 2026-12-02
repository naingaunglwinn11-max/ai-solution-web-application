from flask_wtf import FlaskForm
from wtforms import StringField, TextAreaField, SelectField, SubmitField
from wtforms.validators import DataRequired, Email

# Full list of common countries with dialing codes
COUNTRIES = [
    ('+1', 'United States (+1)'),
    ('+44', 'United Kingdom (+44)'),
    ('+91', 'India (+91)'),
    ('+61', 'Australia (+61)'),
    ('+81', 'Japan (+81)'),
    ('+82', 'South Korea (+82)'),
    ('+95', 'Myanmar (+95)'),
    ('+49', 'Germany (+49)'),
    ('+33', 'France (+33)'),
    ('+39', 'Italy (+39)'),
    ('+7', 'Russia (+7)'),
    ('+86', 'China (+86)'),
    ('+34', 'Spain (+34)'),
    ('+55', 'Brazil (+55)'),
    ('+27', 'South Africa (+27)'),
    ('+64', 'New Zealand (+64)'),
    ('+46', 'Sweden (+46)'),
    ('+31', 'Netherlands (+31)')
    # Add more as needed
]

class ContactForm(FlaskForm):
    name = StringField('Name', validators=[DataRequired()])
    email = StringField('Email', validators=[DataRequired(), Email()])
    phone_code = SelectField('Country Code', choices=COUNTRIES, validators=[DataRequired()])
    phone = StringField('Phone Number', validators=[DataRequired()])
    company = StringField('Company')
    country = StringField('Country', validators=[DataRequired()])  # <-- Changed to StringField
    job_title = StringField('Job Title')
    message = TextAreaField('Message', validators=[DataRequired()])
    submit = SubmitField('Send')
