from flask_wtf import FlaskForm
from wtforms import RadioField, StringField, TextAreaField
from wtforms.validators import DataRequired, Email, Length, Optional


class ReviewForm(FlaskForm):
    name = StringField("Name", validators=[DataRequired(), Length(max=100)])
    email = StringField("Email (private)", validators=[DataRequired(), Length(max=150), Email()], render_kw={"autocomplete": "email", "inputmode": "email"})
    company = StringField("Company or role", validators=[Optional(), Length(max=100)])
    rating = RadioField("Rating", choices=[(str(n), f"{n} of 5") for n in range(1, 6)], validators=[DataRequired()])
    content = TextAreaField("Review", validators=[DataRequired(), Length(min=5, max=1000)])
