from flask_wtf import FlaskForm
from wtforms import StringField, HiddenField, SubmitField
from wtforms.validators import InputRequired, Length

class AgentForm(FlaskForm):
    agent_id = HiddenField()
    agentNum = StringField("Agent Number: ", validators=[InputRequired(), Length(min=1, max=50)])
    agentName = StringField("Agent Name: ", validators=[InputRequired(), Length(min=3, max=50)])
    submit = SubmitField("Save")
