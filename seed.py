import sys

from app import create_app
from app.extensions import db
from app.models import User
from demo_data import add_demo

PASSWORD = "Fixtrack123!"


def add_users():
    users = [
        ("admin", "Sistem Yöneticisi", "admin"),
        ("danisma", "Ayşe Danışman", "reception"),
        ("teknisyen", "Mehmet Tamirci", "technician"),
        ("depo", "Fatma Depocu", "warehouse"),
    ]
    for username, full_name, role in users:
        user = User(username=username, full_name=full_name, role=role)
        user.set_password(PASSWORD)
        db.session.add(user)


def seed(with_demo=True):
    app = create_app()
    with app.app_context():
        db.drop_all()
        db.create_all()

        add_users()
        db.session.commit()
        if with_demo:
            add_demo()
        print("Seed tamam: 4 kullanıcı" + (" ve örnek veriler eklendi." if with_demo else " eklendi (boş veritabanı)."))


if __name__ == "__main__":
    # Gerçek kullanımda örnek veri istemiyorsanız: python seed.py --bos
    seed(with_demo="--bos" not in sys.argv)

