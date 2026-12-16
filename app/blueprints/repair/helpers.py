from flask import abort, flash, redirect, url_for

from app.extensions import db
from app.models import ServiceTicket


def load_ticket(ticket_id):
    return db.session.get(ServiceTicket, ticket_id) or abort(404)


def back(ticket_id):
    return redirect(url_for("tickets.ticket_detail", ticket_id=ticket_id))


def run(action, ticket, success):
    """Servis fonksiyonunu çalıştırır; ValueError'u flash eder."""
    try:
        action()
    except ValueError as exc:
        db.session.rollback()
        flash(str(exc), "error")
    else:
        flash(success, "success")
    return back(ticket.id)
