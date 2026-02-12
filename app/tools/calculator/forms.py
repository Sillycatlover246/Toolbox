from flask_wtf import FlaskForm
from wtforms import FloatField, SelectField, SubmitField
from wtforms.validators import DataRequired

OPS = [
    ("add", "Add (A + B)"),
    ("sub", "Subtract (A - B)"),
    ("mul", "Multiply (A × B)"),
    ("div", "Divide (A ÷ B)"),
    ("pct_of", "Percent of (A% of B)"),
    ("inc_pct", "Increase B by A%"),
    ("dec_pct", "Decrease B by A%"),
]


class CalculatorForm(FlaskForm):
    a = FloatField("A", validators=[DataRequired()])
    b = FloatField("B", validators=[DataRequired()])
    op = SelectField("Operation", choices=OPS, validators=[DataRequired()])
    submit = SubmitField("Calculate")
