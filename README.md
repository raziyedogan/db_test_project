# Mağaza Veritabanı – Test Otomasyon Projesi

Bir e-ticaret veritabanının şemasını, kısıtlarını, veri kalitesini ve iş kurallarını test eden proje: **Python + pytest + SQL (SQLite)**.

Veritabanı her test için bellekte sıfırdan kurulur. Ayrı bir veritabanı sunucusu kurmana gerek yok.

## Neler test ediliyor?

- **Şema:** tablolar, sütun tipleri, NOT NULL, birincil ve yabancı anahtarlar, view ve trigger
- **Kısıtlar (negatif testler):** CHECK, UNIQUE, NOT NULL, FOREIGN KEY, ON DELETE CASCADE
- **Veri kalitesi:** sipariş toplamları, yetim kayıtlar, tekrarlayan e-postalar, tarih tutarlılığı, fiyat kontrolü
- **İş kuralları:** sipariş oluşturma, stok düşme, stok yetersizliği, transaction atomikliği
- **Trigger:** iptal edilen siparişte stok iadesi, çift iptal koruması
- **View:** müşteri özet raporunun doğruluğu

## Sonuçlar

- 18 manuel test senaryosu (`docs/test_senaryolari.md`)
- 42 otomasyon testi: 40 geçti, 2 bilinen hata yüzünden beklendiği gibi kaldı (xfail)
- 2 hata raporu (`docs/hata_raporlari.md`)

## Proje yapısı

```
app/schema.sql            Tablolar, view, trigger
app/seed.sql              Başlangıç verisi
app/magaza.py             Test edilen kod: sipariş oluşturma ve iptal
db/db_helper.py           Testlerin SQL çalıştırdığı yardımcı sınıf
tests/conftest.py         Fixture: her test için temiz veritabanı
tests/test_schema.py           Şema testleri
tests/test_constraints.py      Kısıt testleri
tests/test_data_quality.py     Veri kalitesi testleri
tests/test_business_logic.py   İş kuralı, trigger ve view testleri
docs/                     Manuel senaryolar ve hata raporları
```

## Veritabanı modeli

```
musteriler 1 ──< siparisler 1 ──< siparis_kalemleri >── 1 urunler
```

## Çalıştırma

Windows: `calistir.bat` dosyasına çift tıkla.
Mac/Linux: `./calistir.sh`

Elle:

```bash
python -m venv .venv
.venv\Scripts\activate          # Mac/Linux: source .venv/bin/activate
pip install -r requirements.txt
pytest                          # tüm testler
pytest -m smoke                 # yalnızca kritik testler
```

Rapor: `reports/rapor.html`

Veritabanını elle incelemek için `python -m app.magaza` komutunu çalıştır. Oluşan `magaza.db` dosyasını DB Browser for SQLite ile açabilirsin.
