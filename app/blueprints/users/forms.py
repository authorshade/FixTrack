from flask_wtf import FlaskForm
from wtforms import PasswordField, SelectField, StringField
from wtforms.validators import DataRequired, Email, Length, Optional

from app.constants import ROLE_LABELS, ROLES


def _role_choices():
    return [(value, ROLE_LABELS.get(value, value)) for value in ROLES]


class UserForm(FlaskForm):
    username = StringField(
        "Kullanıcı Adı",
        validators=[DataRequired("Kullanıcı adı boş olamaz."), Length(3, 50)],
    )
    full_name = StringField(
        "Ad Soyad",
        validators=[DataRequired("Ad soyad boş olamaz."), Length(3, 100)],
    )
    email = StringField("E-posta", validators=[Optional(), Email("Geçerli bir e-posta girin.")])
    role = SelectField("Rol", choices=[], validators=[DataRequired()])
    password = PasswordField("Parola")
    confirm_password = PasswordField("Parola (Tekrar)")

    editing_user = None

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.role.choices = _role_choices()

    def validate_password(self, field):
        if self.editing_user is None and not field.data:
            field.errors.append("Yeni kullanıcı için parola zorunludur.")
        elif field.data and len(field.data) < 8:
            field.errors.append("Parola en az 8 karakter olmalıdır.")

    def validate_confirm_password(self, field):
        if self.password.data and field.data != self.password.data:
            field.errors.append("Parolalar eşleşmiyor.")
