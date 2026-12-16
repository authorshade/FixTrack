# Katkıda Bulunma

FixTrack üzerinde çalışmak isteyenler için kısa bir rehber.

## Başlamadan önce

Kurulum adımları `README.md` dosyasındadır. Geliştirme araçları için şunu çalıştırın:

```
pip install -r requirements-dev.txt
```

## Kullanılan teknolojiler

Python 3.11 veya üzeri, Flask, Flask-SQLAlchemy, SQLite, Flask-Login, Flask-WTF, Jinja2, saf CSS, saf JavaScript ve yerel Chart.js kopyası.

Projeyi hafif tutmak için yeni kütüphane eklemeden önce bir konu açıp tartışın. Arayüzde sade renkler kullanılır: siyah, turuncu ve beyaz.

## Kod düzeni

- Her dosya en fazla 120 satır olmalıdır. Aşan dosyalar bölünür.
- Arayüz metinleri Türkçe, kod, değişken ve tablo adları İngilizcedir.
- Durumlar, roller ve geçişler gibi sabitler yalnızca `app/constants.py` dosyasında tanımlanır.
- Route dosyaları ince kalır. İş kuralları `app/services` klasörüne yazılır ve kural ihlalleri `ValueError` ile bildirilir.
- Giriş ve rol kontrolü için `@login_required` ile `@role_required` birlikte kullanılır. Teknisyen yalnızca kendine atanan kayıtlara erişir.
- Şablonlarda satır içi `style` ve `script` kullanılmaz, çünkü güvenlik politikası buna izin vermez. Bunun yerine CSS sınıfı ve ayrı JavaScript dosyası kullanın.
- Her POST formunda `{{ csrf_token() }}` bulunmalıdır.
- Parola, gizli anahtar ve API anahtarı koda yazılmaz.
- Yeni bir blueprint, `app/blueprints/__init__.py` dosyasında `<<BP>>` işaretli satırın üstüne kaydedilir.

## Göndermeden önce

Aşağıdaki komutlar hatasız tamamlanmalıdır:

```
ruff check .
pytest -q
```

Yeni bir özellik ekliyorsanız ilgili test dosyasına bir test ekleyin. Mimari hakkında bilgi için `docs/ARCHITECTURE.md` dosyasına bakın.

## Lisans

Katkılar projenin lisansı olan PolyForm Noncommercial 1.0.0 altında kabul edilir.
