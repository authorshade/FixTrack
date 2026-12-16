# FixTrack

Teknik servis ve cihaz tamir takip otomasyonu.

Küçük bir tamir veya teknik servis işletmesinin servis kaydı, teşhis, parça stoğu, fatura ve teslim süreçlerini tek ekrandan yönetmesini sağlayan basit bir web uygulamasıdır. Teknolojiye hakim olmayan biri de kullanabilsin diye arayüz sade tutulmuştur.

Müşteriye giden SMS ve e-posta bildirimleri simüle edilir. Yalnızca kayıt tutulur, gerçek bir servis veya ücretli bir API kullanılmaz.

## Özellikler

- Müşteri ve cihaz kayıtları
- Servis kaydı açma, teknisyen atama, teşhis ve müşteri onayı
- Parça stoğu, tedarikçiler ve sipariş takibi
- Fatura, kısmi ödeme ve cihaz teslimi, 90 gün garanti
- Servis panosu, panel ve aylık tahsilat raporları, CSV dışa aktarma
- Müşteri için servis kodu ile durum sorgulama sayfası
- Dört kullanıcı rolü: yönetici, danışma, teknisyen, depo

## Gereksinimler

- Python 3.11 veya üzeri

## Kurulum

```
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python seed.py
python run.py
```

Linux ve Mac kullanıcıları etkinleştirme adımında `source .venv/bin/activate` komutunu kullanır.

Uygulama `http://127.0.0.1:5000` adresinde açılır.

`python seed.py` komutu veritabanını oluşturur ve her tablo için 10 örnek kayıt ekler. Yalnızca kullanıcıların olduğu boş bir veritabanı için `python seed.py --bos` komutunu kullanın.

Veritabanı `instance` klasöründe oluşur ve depoya dahil değildir.

## Örnek kullanıcılar

Hepsinin parolası `Fixtrack123!` değeridir.

| Kullanıcı | Rol |
|-----------|-----|
| admin | Yönetici: her şey, raporlar ve kullanıcılar |
| danisma | Kayıt açma, onay, fatura ve teslim |
| teknisyen | Kendine atanan işler, teşhis ve parça kullanımı |
| depo | Stok, tedarikçi ve sipariş |

Gerçek bir ortamda kullanmadan önce parolaları Kullanıcılar ekranından değiştirin.

## Tipik akış

1. Danışma müşteri ve cihaz ekler, yeni kayıt açar ve teknisyen atar.
2. Teknisyen teşhisi girer, danışma müşterinin kararını kaydeder.
3. Onaydan sonra teknisyen parça ekler, stok otomatik düşer. Ardından test edilir ve kayıt hazır olur.
4. Danışma fatura keser, ödeme alır ve cihazı teslim eder.
5. Müşteri `/takip` sayfasından servis kodu ve telefonun son 4 hanesiyle durumu sorar.

## Testler

```
pip install -r requirements-dev.txt
pytest -q
ruff check .
```

## Proje yapısı

| Klasör | İçerik |
|--------|--------|
| `app/blueprints` | İnce route dosyaları |
| `app/services` | İş kuralları |
| `app/models` | Veritabanı modelleri |
| `app/templates` | Jinja2 şablonları |
| `app/static` | Saf CSS, JavaScript ve yerel Chart.js kopyası |
| `tests` | Otomatik testler |

Kodlama kuralları için `CONTRIBUTING.md`, mimari notlar için `docs/ARCHITECTURE.md` dosyalarına bakın.

## Güvenlik

- Parolalar hash olarak saklanır ve en az 8 karakter olmalıdır. Girişte deneme sınırı vardır.
- Tüm formlar CSRF korumalıdır. Çıkış POST ile yapılır.
- Rol kontrolü sunucuda yapılır. Teknisyen yalnızca kendine atanan kayıtları görür.
- Güvenlik başlıkları ve HttpOnly çerez kullanılır.
- Yazma istekleri sıraya alınır, böylece stok ve ödeme yarışları engellenir. Bu nedenle uygulamayı tek süreç olarak çalıştırın.
- Debug modu kapalıdır. Açmak için `FIXTRACK_DEBUG=1` değişkeni gerekir, ağa açık makinede açmayın.
- `SECRET_KEY` ortam değişkeni verilmezse anahtar ilk çalıştırmada `instance/secret.key` dosyasına üretilir.
- HTTPS arkasında yayınlarken `FIXTRACK_HTTPS=1` ve kendi `SECRET_KEY` değerinizi verin.
- İnternete açmadan önce Flask geliştirme sunucusu yerine waitress veya gunicorn kullanın.

## Lisans

Bu proje PolyForm Noncommercial 1.0.0 lisansı altındadır. Tam metin `LICENSE` dosyasındadır.

- Kişisel kullanım, öğrenme, araştırma ve ders projeleri serbesttir.
- Kodu inceleyebilir, değiştirebilir ve lisans metnini koruyarak paylaşabilirsiniz.
- Ticari amaçla kullanım, satış veya ticari bir hizmetin parçası olarak sunma izne tabidir.
- Telif hakkı sahibi projeyi ticari olarak kullanma hakkını saklı tutar.

Ticari kullanım izni için depo sahibiyle GitHub üzerinden iletişime geçin.

Bu lisans yaygın olarak kabul gören açık kaynak tanımına girmez, çünkü ticari kullanımı kısıtlar.

## Üçüncü taraf bileşenler

Chart.js, MIT lisansıyla `app/static/js` klasöründe yerel kopya olarak bulunur. Lisans metni `chart.LICENSE.md` dosyasındadır.
