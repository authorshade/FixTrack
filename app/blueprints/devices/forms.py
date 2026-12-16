import re

from flask_wtf import FlaskForm
from wtforms import SelectField, StringField, TextAreaField
from wtforms.validators import DataRequired, Length, Optional

from app.constants import DEVICE_TYPES


def _type_choices():
    labels = {
        "telefon": "Telefon",
        "bilgisayar": "Bilgisayar",
        "beyaz_esya": "Beyaz Eşya",
        "diger": "Diğer",
    }
    return [(value, labels.get(value, value)) for value in DEVICE_TYPES]


class DeviceForm(FlaskForm):
    type = SelectField("Cihaz Tipi", choices=[], validators=[DataRequired()])
    brand = StringField("Marka", validators=[Optional(), Length(0, 50)])
    model = StringField("Model", validators=[Optional(), Length(0, 50)])
    serial_no = StringField(
        "Seri No",
        validators=[Optional(), Length(5, 20)],
    )
    color = StringField("Renk", validators=[Optional(), Length(0, 30)])
    notes = TextAreaField("Notlar", validators=[Optional(), Length(0, 500)])

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.type.choices = _type_choices()

    def validate_serial_no(self, field):
        value = (field.data or "").strip()
        if value:
            if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._/-]*", value):
                field.errors.append("Seri no yalnızca harf, rakam ve . - _ / içerebilir.")
            field.data = value
