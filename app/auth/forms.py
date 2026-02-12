from flask_wtf import FlaskForm
from wtforms import PasswordField, SubmitField
from wtforms.validators import DataRequired, Length


class AccessCodeForm(FlaskForm):
    access_code = PasswordField(
        "Access Code",
        validators=[DataRequired(), Length(min=8, max=200)]
    )
    submit = SubmitField("Enter")
