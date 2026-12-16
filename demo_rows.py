"""Demo veri satırları (müşteri, cihaz, tedarikçi, parça, şikayet)."""
CUSTOMERS = [
    ("Ali Vural", "05321112233", "Kadıköy"),
    ("Zeynep Kaya", "05334445566", "Üsküdar"),
    ("Murat Şen", "05347778899", "Bursa Nilüfer"),
    ("Elif Demir", "05352223344", "Osmangazi"),
    ("Can Yıldız", "05366667788", "Beşiktaş"),
    ("Selin Aksoy", "05378889900", "Mudanya"),
    ("Burak Çelik", "05301234567", "Gemlik"),
    ("Derya Koç", "05312345678", "Yıldırım"),
    ("Emre Arslan", "05323456789", "Çankaya"),
    ("Gül Öztürk", "05334567890", "Karşıyaka"),
]
DEVICES = [  # (tür, marka, model, seri)
    ("telefon", "Samsung", "Galaxy S22", "SM-S901"),
    ("bilgisayar", "Lenovo", "ThinkPad T480", "LN-T480-77"),
    ("beyaz_esya", "Arçelik", "6030 Çamaşır Mak.", "AR-6030-12"),
    ("telefon", "Apple", "iPhone 11", "IP11-48213"),
    ("bilgisayar", "HP", "Pavilion 15", "HP-PV15-3391"),
    ("telefon", "Xiaomi", "Redmi Note 12", "RN12-90817"),
    ("beyaz_esya", "Bosch", "Bulaşık Mak. SMS46", "BS-SMS46-55"),
    ("diger", "Canon", "Yazıcı G3411", "CN-G3411-08"),
    ("bilgisayar", "Asus", "VivoBook 14", "AS-VB14-7720"),
    ("telefon", "Huawei", "P30 Lite", "HW-P30L-1146"),
]
SUPPLIERS = ["TeknoParça Ltd.", "Bursa Elektronik", "Anadolu Yedek Parça", "Marmara Bilişim", "Ege Teknik",
             "Başkent Komponent", "Yıldız Servis Malzeme", "Mavi Dağıtım", "Hızlı Parça A.Ş.", "Güney Elektronik"]
PARTS = [  # (kod, ad, kategori, alış, satış, stok, kritik)
    ("EKR-IPH11", "iPhone 11 Ekran", "ekran", 900, 1500, 8, 2),
    ("BAT-SAM-A51", "Samsung A51 Batarya", "batarya", 250, 450, 15, 3),
    ("KLP-GEN-4", "Genel Klembe 4mm", "kablo", 15, 35, 4, 5),
    ("FILT-ARC", "Arçelik Filtre", "beyaz_esya", 120, 220, 10, 2),
    ("SSD-480", "480 GB SSD", "disk", 700, 1100, 6, 2),
    ("RAM-8D4", "8 GB DDR4 RAM", "bellek", 450, 750, 1, 2),
    ("PIL-LEN-T480", "ThinkPad T480 Pil", "batarya", 600, 950, 5, 2),
    ("PMP-BOSCH", "Bosch Tahliye Pompası", "beyaz_esya", 200, 380, 7, 2),
    ("SRJ-USBC", "USB-C Şarj Soketi", "soket", 40, 120, 25, 5),
    ("KRT-CANON", "Canon Kartuş Seti", "yazici", 180, 320, 9, 3),
]
COMPLAINTS = [
    "Ekran kırık, dokunmatik çalışmıyor",
    "Açılmıyor, şarj göstergesi yanmıyor",
    "Su alıyor, tahliye yapmıyor",
    "Pil çok hızlı bitiyor",
    "Çok yavaş açılıyor, sık donuyor",
    "Şarj olmuyor, soket gevşek",
    "Çalışırken garip ses çıkarıyor",
    "Kağıt sıkıştırıyor, baskı çıkmıyor",
    "Ekranda dikey çizgiler var",
    "Hoparlörden ses gelmiyor"]
