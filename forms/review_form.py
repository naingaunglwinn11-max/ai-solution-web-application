from flask_wtf import FlaskForm
from wtforms import StringField, TextAreaField, RadioField, SubmitField
from wtforms.validators import DataRequired, Length

class ReviewForm(FlaskForm):
    name = StringField(
        'Name',
        validators=[DataRequired(message="Name is required"), Length(max=100)]
    )

    company = StringField(
        'Company / Position',
        validators=[Length(max=100)]
    )

    rating = RadioField(
        'Rating',
        choices=[('1','1'), ('2','2'), ('3','3'), ('4','4'), ('5','5')],
        validators=[DataRequired(message="Rating is required")]
    )

    content = TextAreaField(
        'Review',
        validators=[
            DataRequired(message="Review content is required"),
            Length(max=1000)
        ]
    )

    submit = SubmitField('Submit Review')
