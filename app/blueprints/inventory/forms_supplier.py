from flask_wtf import FlaskForm
from wtforms import BooleanField, StringField, TextAreaField
from wtforms.validators import DataRequired, Email, Length, Optional

from app.utils.validators import normalize_phone


class SupplierForm(FlaskForm):
    name = StringField("Firma Adı", validators=[DataRequired("Firma adı boş olamaz."), Length(2, 120)])
    phone = StringField("Telefon", validators=[Optional(), Length(0, 20)])
    email = StringField("E-posta", validators=[Optional(), Email("Geçerli bir e-posta girin.")])
    address = TextAreaField("Adres", validators=[Optional(), Length(0, 500)])
    is_active = BooleanField("Aktif", default=True)

    def validate_phone(self, field):
        if not (field.data or "").strip():
            field.data = ""
            return
        try:
            field.data = normalize_phone(field.data)
        except ValueError as exc:
            field.errors.append(str(exc))
