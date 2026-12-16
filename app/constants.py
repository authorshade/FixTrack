ROLES = ("admin", "reception", "technician", "warehouse")

STATUSES = (
    "kabul_edildi",
    "teshis_bekliyor",
    "musteri_onayi_bekliyor",
    "parca_bekliyor",
    "onarimda",
    "test_ediliyor",
    "hazir",
    "teslim_edildi",
    "reddedildi",
    "onarilamadi",
    "iptal",
)

TRANSITIONS = {
    "kabul_edildi": ("teshis_bekliyor", "iptal"),
    "teshis_bekliyor": ("musteri_onayi_bekliyor", "onarilamadi", "iptal"),
    "musteri_onayi_bekliyor": ("onarimda", "parca_bekliyor", "reddedildi", "iptal"),
    "parca_bekliyor": ("onarimda", "iptal"),
    "onarimda": ("parca_bekliyor", "test_ediliyor", "onarilamadi"),
    "test_ediliyor": ("onarimda", "hazir"),
    "hazir": ("teslim_edildi",),
    "reddedildi": ("teslim_edildi", "iptal"),
    "onarilamadi": ("teslim_edildi",),
    "teslim_edildi": (),
    "iptal": (),
}

PRIORITIES = ("normal", "acil")
DEVICE_TYPES = ("telefon", "bilgisayar", "beyaz_esya", "diger")
PAYMENT_METHODS = ("nakit", "kart", "havale")
VAT_RATE = 0.20
WARRANTY_DAYS = 90

STATUS_LABELS = {
    "kabul_edildi": "Kabul Edildi",
    "teshis_bekliyor": "Teşhis Bekliyor",
    "musteri_onayi_bekliyor": "Müşteri Onayı Bekliyor",
    "parca_bekliyor": "Parça Bekliyor",
    "onarimda": "Onarımda",
    "test_ediliyor": "Test Ediliyor",
    "hazir": "Hazır",
    "teslim_edildi": "Teslim Edildi",
    "reddedildi": "Reddedildi",
    "onarilamadi": "Onarılamadı",
    "iptal": "İptal",
}

ROLE_LABELS = {
    "admin": "Yönetici",
    "reception": "Kayıtçı",
    "technician": "Teknisyen",
    "warehouse": "Depo",
}
