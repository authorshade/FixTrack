from flask_wtf import FlaskForm
from wtforms import BooleanField, DecimalField, IntegerField, SelectField, StringField
from wtforms.validators import DataRequired, Length, NumberRange, Optional

from app.models import Part, Supplier
from app.utils.numbers import MAX_QTY, finite_money


class PartForm(FlaskForm):
    sku = StringField("Stok Kodu", validators=[DataRequired("Stok kodu boş olamaz."), Length(2, 40)])
    name = StringField("Parça Adı", validators=[DataRequired("Parça adı boş olamaz."), Length(2, 120)])
    category = StringField("Kategori", validators=[Optional(), Length(0, 50)])
    unit_cost = DecimalField("Alış Fiyatı (TL)", places=2, validators=[finite_money])
    sale_price = DecimalField("Satış Fiyatı (TL)", places=2, validators=[finite_money])
    stock_qty = IntegerField(
        "Başlangıç Stoku", default=0,
        validators=[NumberRange(0, MAX_QTY, "Stok 0 ile %d arasında olmalıdır." % MAX_QTY)],
    )
    min_stock = IntegerField(
        "Kritik Stok Seviyesi", default=0,
        validators=[NumberRange(0, MAX_QTY, "Seviye 0 ile %d arasında olmalıdır." % MAX_QTY)],
    )
    supplier_id = SelectField("Tedarikçi", coerce=int, choices=[])
    is_active = BooleanField("Aktif", default=True)

    editing_part = None

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        suppliers = Supplier.query.filter_by(is_active=True).order_by(Supplier.name).all()
        self.supplier_id.choices = [(0, "Seçilmedi")] + [(s.id, s.name) for s in suppliers]

    def validate_sku(self, field):
        field.data = (field.data or "").strip().upper()
        other = Part.query.filter(Part.sku == field.data)
        if self.editing_part is not None:
            other = other.filter(Part.id != self.editing_part.id)
        if other.first():
            field.errors.append("Bu stok kodu zaten kullanılıyor.")
