"""
Veri kalitesi testleri: tablolardaki mevcut veri tutarlı mı?
Kalıp: "hatalı kayıtları bulan" bir sorgu yaz, sonucun BOŞ olmasını bekle.
"""
import pytest


@pytest.mark.smoke
def test_siparis_toplami_kalemlerin_toplamina_esit(db):
    hatali = db.sorgu("""
        SELECT s.id, s.toplam, SUM(k.adet * k.birim_fiyat) AS hesaplanan
        FROM siparisler s
        JOIN siparis_kalemleri k ON k.siparis_id = s.id
        GROUP BY s.id, s.toplam
        HAVING ABS(s.toplam - SUM(k.adet * k.birim_fiyat)) > 0.001
    """)
    assert hatali == []


def test_yetim_siparis_kalemi_yok(db):
    """Siparişi silinmiş ama kendisi kalmış kalem var mı?"""
    hatali = db.sorgu("""
        SELECT k.id
        FROM siparis_kalemleri k
        LEFT JOIN siparisler s ON s.id = k.siparis_id
        WHERE s.id IS NULL
    """)
    assert hatali == []


def test_kalemsiz_siparis_yok(db):
    hatali = db.sorgu("""
        SELECT s.id
        FROM siparisler s
        WHERE NOT EXISTS (SELECT 1 FROM siparis_kalemleri k WHERE k.siparis_id = s.id)
    """)
    assert hatali == []


def test_email_formati_gecerli(db):
    hatali = db.sorgu("SELECT id, email FROM musteriler WHERE email NOT LIKE '%_@_%._%'")
    assert hatali == []


def test_ayni_email_iki_musteride_yok(db):
    hatali = db.sorgu("""
        SELECT LOWER(email) AS email, COUNT(*) AS adet
        FROM musteriler
        GROUP BY LOWER(email)
        HAVING COUNT(*) > 1
    """)
    assert hatali == []


def test_siparis_tarihi_kayit_tarihinden_once_olamaz(db):
    hatali = db.sorgu("""
        SELECT s.id, s.tarih, m.kayit_tarihi
        FROM siparisler s
        JOIN musteriler m ON m.id = s.musteri_id
        WHERE s.tarih < m.kayit_tarihi
    """)
    assert hatali == []


def test_kalem_fiyati_urun_fiyatini_asmaz(db):
    """Müşteriden ürünün liste fiyatından fazla para alınmış mı?"""
    hatali = db.sorgu("""
        SELECT k.id
        FROM siparis_kalemleri k
        JOIN urunler u ON u.id = k.urun_id
        WHERE k.birim_fiyat > u.fiyat
    """)
    assert hatali == []
