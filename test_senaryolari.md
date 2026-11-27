# Manuel Test Senaryoları

**Hazırlık:** `python -m app.magaza` komutu proje klasöründe `magaza.db` dosyasını oluşturur. Dosyayı [DB Browser for SQLite](https://sqlitebrowser.org/) ile aç ve sorguları **Execute SQL** sekmesinde çalıştır.
Her denemeden sonra komutu tekrar çalıştırırsan veritabanı başlangıç haline döner.

| ID | Senaryo | SQL / Adım | Beklenen | Durum | Otomasyon |
|---|---|---|---|---|---|
| TC-01 | Tablolar mevcut | `SELECT name FROM sqlite_master WHERE type='table'` | 4 tablo | Geçti | ✔ |
| TC-02 | Ürün fiyatı 0 olamaz | `INSERT INTO urunler (ad,fiyat,stok) VALUES ('X',0,1)` | CHECK hatası | Geçti | ✔ |
| TC-03 | Stok negatif olamaz | `UPDATE urunler SET stok=-1 WHERE id=1` | CHECK hatası | Geçti | ✔ |
| TC-04 | Geçersiz sipariş durumu | `UPDATE siparisler SET durum='KAYBOLDU' WHERE id=1` | CHECK hatası | Geçti | ✔ |
| TC-05 | Aynı ürün adı | `INSERT INTO urunler (ad,fiyat,stok) VALUES ('Kupa',99,1)` | UNIQUE hatası | Geçti | ✔ |
| TC-06 | Aynı e-posta | `INSERT INTO musteriler (ad,email,kayit_tarihi) VALUES ('B','ayse@ornek.com','2026-09-01')` | UNIQUE hatası | **Kaldı – HATA-001** | ✔ |
| TC-07 | Olmayan ürüne kalem | `INSERT INTO siparis_kalemleri (siparis_id,urun_id,adet,birim_fiyat) VALUES (1,999,1,10)` | FOREIGN KEY hatası | Geçti | ✔ |
| TC-08 | Siparişi olan müşteri silinemez | `DELETE FROM musteriler WHERE id=1` | FOREIGN KEY hatası | Geçti | ✔ |
| TC-09 | Sipariş silinince kalemleri silinir | `DELETE FROM siparisler WHERE id=1` sonra kalemleri say | 0 kalem | Geçti | ✔ |
| TC-10 | Sipariş toplamı doğru | Toplam ile `SUM(adet*birim_fiyat)` karşılaştırması | Fark yok | Geçti | ✔ |
| TC-11 | Yetim kalem yok | `LEFT JOIN` ile siparişsiz kalem arama | 0 satır | Geçti | ✔ |
| TC-12 | Sipariş oluşturma stoğu düşer | 3 kupa + 1 filtre kahve siparişi | Kupa 97, kahve 49 | Geçti | ✔ |
| TC-13 | Başarısız sipariş iz bırakmaz | 1 kupa + 5 termos siparişi | Stok ve sipariş sayısı değişmez | **Kaldı – HATA-002** | ✔ |
| TC-14 | İptalde stok iadesi | `UPDATE siparisler SET durum='IPTAL' WHERE id=5` | Kahve 52, kupa 101 | Geçti | ✔ |
| TC-15 | Çift iptal | Aynı UPDATE'i iki kez çalıştır | Kahve yine 52 | Geçti | ✔ |
| TC-16 | Müşteri özeti | `SELECT * FROM musteri_ozet` | Ayşe: 2 sipariş, 4000 | Geçti | ✔ |
| TC-17 | Sipariş durumu geri alınabilir mi | İptal edilen 4 nolu siparişi `UPDATE ... SET durum='HAZIRLANIYOR'` yap, stoğa bak | Termos stoğu ne oldu? İş kuralı ne olmalı? | Çalıştırılmadı | – |
| TC-18 | Büyük/küçük harf farklı e-posta | `'AYSE@ornek.com'` ile müşteri ekle, `test_ayni_email_iki_musteride_yok` sorgusunu çalıştır | Tekrar olarak yakalanmalı | Çalıştırılmadı | – |

**TC-17 ve TC-18 senin için.** TC-17'de beklenen sonuç bilerek boş bırakıldı. Sonucu gözlemle ve bunun bir hata olup olmadığına kendin karar ver.
