# Katkı ve Kodlama Standartları

**Teknoloji (sabit):** Python 3.11+, Flask (factory + blueprint), Flask-SQLAlchemy, SQLite, Flask-Login,
Flask-WTF, Jinja2, saf CSS (siyah #0D0D0D, turuncu #FF6A00, beyaz), vanilla JS, Chart.js (yerel kopya).
Başka kütüphane eklemeyin; gradyan ve süs amaçlı efektlerden kaçının.

**Kod**
- Dosya başına en fazla 120 satır (kesin sınır 150); aşarsa bölün.
- Arayüz metinleri Türkçe; kod, değişken ve tablo adları İngilizce.
- Sabitler (durumlar, roller, geçişler) yalnızca `app/constants.py` içinden alınır.
- Route ince kalır, iş mantığı `app/services/` içine yazılır; kural ihlali `ValueError` ile bildirilir.
- Yetki: `@login_required` + `@role_required(...)`. Teknisyen yalnızca kendi kayıtlarına erişir.
- Şablonlarda satır içi `style=` ve `<script>` gövdesi yok (CSP buna izin vermez); CSS sınıfı kullanın.
- Her POST formunda `{{ csrf_token() }}` bulunur. Gizli anahtar, parola veya API anahtarı koda yazılmaz.
- Yeni blueprint `app/blueprints/__init__.py` içindeki `return None  # <<BP>>` satırının üstüne kaydedilir.

**Kontrol:** `ruff check .` ve `pytest -q` hatasız geçmelidir. Mimari için `docs/ARCHITECTURE.md`.
