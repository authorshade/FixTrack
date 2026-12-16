from flask_wtf import FlaskForm
from wtforms import BooleanField, DateField, SelectField, StringField, TextAreaField
from wtforms.validators import DataRequired, Length, Optional

from app.constants import PRIORITIES

PRIORITY_LABELS = {"normal": "Normal", "acil": "Acil"}


class TicketForm(FlaskForm):
    device_id = SelectField("Cihaz", coerce=int, choices=[])
    complaint = TextAreaField(
        "Şikayet",
        validators=[
            DataRequired("Şikayet boş olamaz."),
            Length(10, 1000, "Şikayet 10-1000 karakter olmalıdır."),
        ],
    )
    intake_condition = TextAreaField(
        "Cihazın Teslim Alınma Durumu", validators=[Optional(), Length(0, 500)]
    )
    accessories = StringField("Aksesuarlar", validators=[Optional(), Length(0, 300)])
    priority = SelectField(
        "Öncelik",
        choices=[(p, PRIORITY_LABELS[p]) for p in PRIORITIES],
    )
    estimated_delivery = DateField("Tahmini Teslim", validators=[Optional()])
    confirm_duplicate = BooleanField("Yine de yeni kayıt aç")
