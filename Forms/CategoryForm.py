from flask_wtf import FlaskForm

from wtforms import StringField, HiddenField, SubmitField
from wtforms.validators import InputRequired, Length

class CategoryForm(FlaskForm):
    category_id = HiddenField()
    categoryName = StringField("Category Name: ", validators=[InputRequired(), Length(min=3, max=50)])
    categoryCode = StringField("Category Code: ", validators=[InputRequired(), Length(min=1, max=50)])
    submit = SubmitField("Save")