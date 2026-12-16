# Mimari

FixTrack, Flask uygulama fabrikası ve blueprint düzeniyle yazılmış küçük bir web uygulamasıdır. Veriler SQLite içinde tutulur.

## Katmanlar

| Katman | Klasör | Görev |
|--------|--------|-------|
| Route | `app/blueprints` | İstekleri alır, formu doğrular, servisi çağırır ve sonucu şablona verir |
| Servis | `app/services` | İş kurallarını uygular. Kural ihlalinde `ValueError` fırlatır, route bunu kullanıcıya gösterir |
| Model | `app/models` | Veritabanı tabloları |
| Yardımcı | `app/utils` | Rol kontrolü, doğrulama, arama, kod üretimi, hız sınırı ve yazma kilidi |
| Şablon | `app/templates` | Jinja2 sayfaları. Ortak parçalar `_macros.html` içindedir |

Arayüz metinleri Türkçe, kod, değişken ve tablo adları İngilizcedir. Durumlar, roller ve geçişler gibi sabitler yalnızca `app/constants.py` dosyasında tanımlıdır.

## Roller

| Rol | Yetki |
|-----|-------|
| admin | Her şey, raporlar ve kullanıcı yönetimi |
| reception | Müşteri, cihaz, kayıt açma, müşteri onayı, fatura, ödeme ve teslim |
| technician | Kendine atanan işler, teşhis, durum değişikliği, not ve parça kullanımı |
| warehouse | Parça, stok, tedarikçi ve sipariş |

## Servis kaydı durumları

Bir kayıt yalnızca aşağıdaki geçişlerle ilerler.

| Durum | Sonraki durumlar |
|-------|------------------|
| kabul_edildi | teshis_bekliyor, iptal |
| teshis_bekliyor | musteri_onayi_bekliyor, onarilamadi, iptal |
| musteri_onayi_bekliyor | onarimda, parca_bekliyor, reddedildi, iptal |
| parca_bekliyor | onarimda, iptal |
| onarimda | parca_bekliyor, test_ediliyor, onarilamadi |
| test_ediliyor | onarimda, hazir |
| hazir | teslim_edildi |
| reddedildi | teslim_edildi, iptal |
| onarilamadi | teslim_edildi |
| teslim_edildi | yok |
| iptal | yok |

## Veri modeli

Tüm tablolarda `id`, `created_at` ve `updated_at` alanları vardır.

| Model | Önemli alanlar |
|-------|----------------|
| User | username, password_hash, full_name, role, is_active |
| Customer | full_name, phone, email, address, notes |
| Device | customer_id, type, brand, model, serial_no |
| ServiceTicket | code, customer_id, device_id, technician_id, complaint, priority, status, customer_approval, warranty_until |
| Diagnosis | ticket_id, technician_id, findings, fault_category, labor_cost, repairable |
| StatusHistory | ticket_id, from_status, to_status, changed_by, note |
| TicketNote | ticket_id, user_id, body |
| Supplier | name, phone, email, address |
| Part | sku, name, category, unit_cost, sale_price, stock_qty, min_stock, supplier_id |
| StockMovement | part_id, type, qty, ticket_id, user_id |
| TicketPart | ticket_id, part_id, qty, unit_price |
| PartOrder | supplier_id, part_id, qty, status, ordered_at, received_at |
| Invoice | invoice_no, ticket_id, labor_total, parts_total, vat_amount, grand_total, status |
| Payment | invoice_id, amount, method, paid_at, user_id |
| Notification | ticket_id, customer_id, channel, message, status |

## İş kuralları

- Servis kodu ve fatura numarası yıllık sıralıdır. Örnekler: SRV-2026-00001 ve FTR-2026-00001.
- Teknisyen atanmadan teşhis girilemez. Teşhis olmadan müşteriye teklif sunulamaz.
- Müşteri onayı olmadan parça kullanılamaz.
- Kullanılan parça stoktan düşer. Stok yetersizse işlem reddedilir ve stok hiçbir zaman eksiye düşmez.
- Stok miktarı kritik seviyeye eşit veya altına inerse parça panelde uyarı olarak görünür.
- Fatura toplamı işçilik ile parça tutarının toplamıdır ve üzerine yüzde 20 KDV eklenir.
- Fatura yalnızca hazır, reddedilmiş veya onarılamamış kayıtlar için kesilir. Toplamı sıfır olan fatura otomatik ödenmiş sayılır.
- Teslim için fatura tamamen ödenmiş olmalıdır. Teslimde 90 günlük garanti başlar.
- Kayıt iptal edilirse kullanılan parçalar stoğa geri döner.
- Servis kayıtları ve faturalar silinmez.
- Aynı müşteri için aynı seri numaralı ikinci bir cihaz eklenemez.

## Sayfalar

| Alan | Adres | Erişim |
|------|-------|--------|
| Giriş ve parola | `/auth` | Herkes |
| Panel ve raporlar | `/reports` | admin, reception |
| Servis kayıtları ve pano | `/tickets` | admin, reception, technician |
| Teşhis, onay ve durum | `/repair` | admin, reception, technician |
| Müşteriler | `/customers` | admin, reception, technician |
| Cihazlar | `/devices` | admin, reception |
| Parça, tedarikçi ve sipariş | `/inventory` | admin, warehouse, technician |
| Faturalar ve ödemeler | `/billing` | admin, reception |
| Bildirimler | `/notifications` | admin, reception |
| Kullanıcılar | `/users` | admin |
| Müşteri sorgulama | `/takip` | Herkes |

## Güvenlik

- Giriş ve `/takip` sorguları için bellek içi deneme sınırı vardır.
- Her yanıta güvenlik başlıkları eklenir. Satır içi stil ve betik kullanılmadığı için içerik güvenlik politikası sıkı tutulabilir.
- Yazma istekleri tek bir kilitle sıraya alınır. Bu yüzden uygulama tek süreç olarak çalıştırılmalıdır.
- Bildirimler gerçekten gönderilmez, yalnızca `Notification` tablosuna kaydedilir.

## Testler

Testler `tests` klasöründe bulunur ve `pytest -q` ile çalışır. Kod stili `ruff check .` ile denetlenir.
