from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, SubmitField
from wtforms.validators import DataRequired, Length

class AdminLoginForm(FlaskForm):
    username = StringField('Username', validators=[DataRequired(), Length(min=3, max=50)], render_kw={'autocomplete': 'username'})
    password = PasswordField('Password', validators=[DataRequired(), Length(min=6)], render_kw={'autocomplete': 'current-password'})
    submit = SubmitField('Login')
