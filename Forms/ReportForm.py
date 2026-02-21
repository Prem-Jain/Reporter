from flask_wtf import FlaskForm
from wtforms import IntegerField, SelectField, SubmitField, DateField, HiddenField
from wtforms.validators import InputRequired, Optional

class ReportForm(FlaskForm):
    report_id = HiddenField()
    date = DateField("Date:", validators=[InputRequired()]) 
    agent_id = SelectField("Agent:", coerce=int, validators=[InputRequired()])
    category_id = SelectField("Category:", coerce=int, validators=[InputRequired()])
    price = IntegerField("Price:", validators=[InputRequired()])
    bags = IntegerField("Bags:", validators=[InputRequired()])
    kgs = IntegerField("Kgs:", validators=[Optional()], default=0)
    submit = SubmitField("Save")