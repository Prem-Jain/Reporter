from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, SubmitField
from wtforms.validators import DataRequired, Length, EqualTo

class SignupForm(FlaskForm):
    org_name = StringField('Organization Name', validators=[DataRequired(), Length(min=2, max=200)])
    username = StringField('Admin Username', validators=[DataRequired(), Length(min=4, max=100)])
    password = PasswordField('Admin Password', validators=[DataRequired(), Length(min=6)])
    confirm_password = PasswordField('Confirm Password', validators=[DataRequired(), EqualTo('password')])
    submit = SubmitField('Request Account')
