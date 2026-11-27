# Hata Raporları

## HATA-001: Aynı e-posta adresiyle birden fazla müşteri kaydedilebiliyor

| Alan | Değer |
|---|---|
| Bileşen | `musteriler` tablosu (`app/schema.sql`) |
| Önem | Yüksek (veri bütünlüğü) |
| Öncelik | Yüksek |
| Durum | Açık |
| Otomasyon testi | `tests/test_constraints.py::test_ayni_email_ile_ikinci_musteri_eklenemez` |

**Adımlar:**
```sql
INSERT INTO musteriler (ad, email, kayit_tarihi)
VALUES ('Başka Ayşe', 'ayse@ornek.com', '2026-09-01');
```

**Beklenen:** `UNIQUE constraint failed` hatası, kayıt eklenmez.
**Gerçekleşen:** Kayıt eklenir. Artık `ayse@ornek.com` adresine sahip iki müşteri var.

**Etkisi:** Giriş, şifre sıfırlama ve raporlama yanlış müşteriyi bulabilir. Müşteri harcamaları iki kayda bölünür.

**Kök neden:** `email` sütununda `UNIQUE` kısıtı tanımlı değil.

**Öneri:** `email TEXT NOT NULL UNIQUE`. Ayrıca mevcut veride tekrarları bulmak için:
```sql
SELECT LOWER(email), COUNT(*) FROM musteriler GROUP BY LOWER(email) HAVING COUNT(*) > 1;
```

---

## HATA-002: Başarısız sipariş, stokta ve siparişlerde iz bırakıyor (atomik değil)

| Alan | Değer |
|---|---|
| Bileşen | `siparis_olustur()` (`app/magaza.py`) |
| Önem | Kritik (stok ve para tutarsızlığı) |
| Öncelik | Yüksek |
| Durum | Açık |
| Otomasyon testi | `tests/test_business_logic.py::test_basarisiz_siparis_hicbir_iz_birakmaz` |

**Adımlar:**
1. Kupa stoğunu not et: 100. Termos stoğu: 2.
2. Tek siparişte 1 kupa ve 5 termos iste: `siparis_olustur(conn, 5, [(2, 1), (5, 5)])`.
3. Termos stoğu yetmediği için `StokYetersizHatasi` alınır.
4. Kupa stoğuna ve `siparisler` tablosuna bak.

**Beklenen:** Hiçbir şey değişmez. Kupa stoğu 100 kalır, yeni sipariş kaydı oluşmaz.
**Gerçekleşen:** Kupa stoğu 99'a düşer. `siparisler` tablosunda toplamı 0 olan, yarım kalmış bir sipariş kaydı oluşur.

**Kök neden:** Fonksiyon her adımdan sonra `commit` yapıyor. Hata çıktığında `rollback` yapılmıyor ve önceki adımlar kalıcı oluyor.

**Öneri:** Tüm işlemi tek bir transaction içinde yap, sadece sonda `commit` et. Hata durumunda `rollback` çağır:
```python
try:
    ...  # tüm adımlar, ara commit olmadan
    conn.commit()
except Exception:
    conn.rollback()
    raise
```

---

## Hata düzeltilince ne olur?

Bu testler `@pytest.mark.xfail(strict=True)` ile işaretli. Hata düzeltilince test geçmeye başlar ve pytest bunu **FAILED [XPASS]** olarak gösterir. Bu, "hata düzeldi, xfail işaretini kaldır" anlamına gelir.
