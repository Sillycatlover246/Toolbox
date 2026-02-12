from flask_wtf import FlaskForm
from wtforms import FloatField, SelectField, SubmitField
from wtforms.validators import DataRequired, NumberRange

UNITS = [
    ("g", "grams (g)"),
    ("oz", "ounces (oz)"),
    ("kg", "kilograms (kg)"),
    ("lb", "pounds (lb)"),
    ("ml", "milliliters (ml)"),
    ("floz", "fluid ounces (fl oz)"),
    ("cm", "centimeters (cm)"),
    ("in", "inches (in)"),
]


class UnitConverterForm(FlaskForm):
    value = FloatField("Value", validators=[
                       DataRequired(), NumberRange(min=0)])
    from_unit = SelectField("From", choices=UNITS, validators=[DataRequired()])
    to_unit = SelectField("To", choices=UNITS, validators=[DataRequired()])
    submit = SubmitField("Convert")
