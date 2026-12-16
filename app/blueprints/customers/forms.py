from flask_wtf import FlaskForm
from wtforms import StringField, TextAreaField
from wtforms.validators import DataRequired, Email, Length, Optional

from app.utils.validators import normalize_phone, validate_name


class CustomerForm(FlaskForm):
    full_name = StringField(
        "Ad Soyad",
        validators=[DataRequired("Ad soyad boş olamaz."), Length(3, 100)],
    )
    phone = StringField(
        "Telefon",
        validators=[DataRequired("Telefon boş olamaz."), Length(10, 25)],
    )
    email = StringField("E-posta", validators=[Optional(), Email("Geçerli bir e-posta girin.")])
    address = TextAreaField("Adres", validators=[Optional(), Length(0, 500)])
    notes = TextAreaField("Notlar", validators=[Optional(), Length(0, 500)])

    def validate_full_name(self, field):
        try:
            field.data = validate_name(field.data)
        except ValueError as exc:
            field.errors.append(str(exc))

    def validate_phone(self, field):
        try:
            field.data = normalize_phone(field.data)
        except ValueError as exc:
            field.errors.append(str(exc))
