# FixTrack Mimari Notları

Flask uygulama fabrikası + blueprint düzeni. Route'lar ince tutulur, iş kuralları `app/services/` altındadır;
kurallar ihlal edilince servisler `ValueError` fırlatır, route bunu kullanıcıya gösterir.
Arayüz Türkçe, kod/değişken/tablo adları İngilizce. Sabitler yalnızca `app/constants.py` içinde tanımlanır.

## Sabitler (app/constants.py, birebir)
ROLES = admin, reception, technician, warehouse
STATUSES = kabul_edildi, teshis_bekliyor, musteri_onayi_bekliyor, parca_bekliyor, onarimda, test_ediliyor, hazir, teslim_edildi, reddedildi, onarilamadi, iptal
TRANSITIONS:
 kabul_edildi -> teshis_bekliyor, iptal
 teshis_bekliyor -> musteri_onayi_bekliyor, onarilamadi, iptal
 musteri_onayi_bekliyor -> onarimda, parca_bekliyor, reddedildi, iptal
 parca_bekliyor -> onarimda, iptal
 onarimda -> parca_bekliyor, test_ediliyor, onarilamadi
 test_ediliyor -> onarimda, hazir
 hazir -> teslim_edildi
 reddedildi -> teslim_edildi, iptal
 onarilamadi -> teslim_edildi
 teslim_edildi, iptal -> (yok)
PRIORITIES = normal, acil | DEVICE_TYPES = telefon, bilgisayar, beyaz_esya, diger
PAYMENT_METHODS = nakit, kart, havale | VAT_RATE = 0.20 | WARRANTY_DAYS = 90
STATUS_LABELS, ROLE_LABELS: Türkçe karşılıklar sözlüğü.

## Modeller (ortak: id, created_at, updated_at -> TimestampMixin)
User(users): username uniq, password_hash, full_name, email, role, is_active
Customer(customers): full_name, phone, email, address, notes, is_active
Device(devices): customer_id FK, type, brand, model, serial_no, color, notes
ServiceTicket(service_tickets): code uniq, customer_id, device_id, received_by FK users, technician_id FK users null, complaint, intake_condition, accessories, priority, status, estimated_delivery date null, delivered_at null, warranty_until null, customer_approval (bekliyor|onaylandi|reddedildi)
Diagnosis(diagnoses): ticket_id, technician_id, findings, fault_category, labor_cost Numeric(10,2), repairable bool
StatusHistory(ticket_status_history): ticket_id, from_status null, to_status, changed_by FK, note, changed_at
TicketNote(ticket_notes): ticket_id, user_id, body
Supplier(suppliers): name, phone, email, address, is_active
Part(parts): sku uniq, name, category, unit_cost, sale_price, stock_qty int, min_stock int, supplier_id null, is_active
StockMovement(stock_movements): part_id, type (giris|cikis|duzeltme), qty, ticket_id null, user_id, note
TicketPart(ticket_parts): ticket_id, part_id, qty, unit_price
PartOrder(part_orders): supplier_id, part_id, qty, status (siparis_verildi|teslim_alindi|iptal), ordered_at, received_at null
Invoice(invoices): invoice_no uniq, ticket_id uniq, labor_total, parts_total, subtotal, vat_amount, grand_total, status (odenmedi|kismi|odendi), issued_at
Payment(payments): invoice_id, amount, method, paid_at, user_id
Notification(notifications): ticket_id, customer_id, channel (sms|email), template_key, message, status (gonderildi|hata), sent_at

## İş kuralları
BR1 kodlar yıllık sıralı: SRV-YYYY-00001, FTR-YYYY-00001. BR2 teknisyen atanmadan teşhis yok, teşhissiz teklif yok.
BR3 müşteri onayı (customer_approval=onaylandi) olmadan parça kullanımı yok. BR4 parça kullanımı stoktan düşer, yetersizse ValueError.
BR5 stok_qty <= min_stock ise kritik stok. BR6 toplam = işçilik + parça, KDV %20; fatura yalnızca hazir/reddedildi/onarilamadi durumunda.
BR7 teslim için fatura odendi olmalı; teslimde warranty_until = bugün + 90 gün. BR8 estimated_delivery geçmiş ve durum kapalı değilse gecikmiş.
BR9 servis kaydı ve fatura silinmez. BR10 aynı seri no ile açık kayıt varsa uyarı.
Doğrulama: telefon 10-11 hane rakam (normalize), ad min 3 karakter, şikayet 10-1000 karakter, tutar/adet > 0.

## Rol - yetki
admin: her şey. reception: müşteri, cihaz, kabul, fatura, ödeme, teslim, onay kaydı. technician: kendi işleri (teşhis, durum, not, parça kullanımı). warehouse: parça, stok, tedarikçi, sipariş.

## Blueprint ve endpoint adları (birebir uy)
main "/" : main.index
auth "/auth": auth.login, auth.logout, auth.change_password
users "/users": users.list_users, new_user, edit_user, toggle_user
customers "/customers": list_customers, new_customer, edit_customer, customer_detail
devices "/devices": devices.new_device, edit_device
tickets "/tickets": list_tickets, new_ticket, ticket_detail, ticket_receipt, board
repair "/repair": assign, save_diagnosis, set_approval, change_ticket_status, add_note
inventory "/inventory": list_parts, new_part, edit_part, adjust_stock, add_ticket_part, remove_ticket_part, list_suppliers, new_supplier, edit_supplier, list_orders, new_order, receive_order, cancel_order
notifications "/notifications": list_notifications
billing "/billing": list_invoices, invoice_detail, invoice_print, create_invoice, add_payment, deliver
reports "/reports": dashboard, reports_index, export_csv
public "/takip": public.lookup
Menü (app/utils/menu.py): Panel reports.dashboard (hepsi) | Servis Kayıtları tickets.list_tickets (admin,reception,technician) | Yeni Kayıt tickets.new_ticket (admin,reception) | Pano tickets.board (admin,technician) | Müşteriler customers.list_customers (admin,reception,technician) | Parça/Stok inventory.list_parts (admin,warehouse,technician) | Sipariş inventory.list_orders (admin,warehouse) | Faturalar billing.list_invoices (admin,reception) | Bildirimler notifications.list_notifications (admin,reception) | Raporlar reports.reports_index (admin) | Kullanıcılar users.list_users (admin)

## Şablon/CSS sözleşmesi
base.html bloklar: title, content, scripts. _macros.html: field(f), status_badge(s), pager(p, endpoint, **kw). CSS sınıfları: .btn .btn-primary .btn-outline .btn-danger .btn-sm, .card, .card-grid, .table-wrap > .table, .badge .badge-orange/.badge-dark/.badge-green/.badge-red/.badge-gray, .form-group, .form-row, .toolbar, .pagination, .flash, .timeline, .empty-state, .page-title.
