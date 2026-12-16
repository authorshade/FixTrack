from datetime import date


def next_code(prefix, model, field="code"):
    """'PREFIX-YYYY-00001' biçiminde, o yılın sıradaki kodunu üretir."""
    stem = f"{prefix}-{date.today().year}-"
    column = getattr(model, field)
    last = (
        model.query.filter(column.like(stem + "%"))
        .order_by(column.desc())
        .first()
    )
    number = int(getattr(last, field).rsplit("-", 1)[1]) + 1 if last else 1
    return f"{stem}{number:05d}"
