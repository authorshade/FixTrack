from flask_wtf import FlaskForm
from wtforms import IntegerField, SelectField
from wtforms.validators import NumberRange

from app.models import Part, Supplier
from app.utils.numbers import MAX_QTY


class OrderForm(FlaskForm):
    supplier_id = SelectField("Tedarikçi", coerce=int, choices=[])
    part_id = SelectField("Parça", coerce=int, choices=[])
    qty = IntegerField("Adet", validators=[NumberRange(1, MAX_QTY, "Adet 1 ile %d arasında olmalıdır." % MAX_QTY)])

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        suppliers = Supplier.query.filter_by(is_active=True).order_by(Supplier.name).all()
        parts = Part.query.filter_by(is_active=True).order_by(Part.name).all()
        self.supplier_id.choices = [(s.id, s.name) for s in suppliers]
        self.part_id.choices = [(p.id, "%s (stok: %d)" % (p.name, p.stock_qty)) for p in parts]
