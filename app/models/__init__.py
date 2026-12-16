# Models package. Model dosyaları M1 modüllerinde eklenecek.
from app.models.billing import Invoice, Payment  # noqa: F401
from app.models.customer import Customer, Device  # noqa: F401
from app.models.notification import Notification  # noqa: F401
from app.models.order import PartOrder  # noqa: F401
from app.models.part import (  # noqa: F401
    Part,
    StockMovement,
    Supplier,
    TicketPart,
)
from app.models.ticket import ServiceTicket  # noqa: F401
from app.models.ticket_extra import Diagnosis, StatusHistory, TicketNote  # noqa: F401
from app.models.user import User  # noqa: F401

