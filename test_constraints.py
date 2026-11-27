"""
Kısıt (constraint) testleri: veritabanı hatalı veriyi reddediyor mu?
Hatalı INSERT/UPDATE'in IntegrityError fırlatması bekleniyor.
"""
import sqlite3

import pytest


def test_musteri_adi_bos_olamaz(db):
    with pytest.raises(sqlite3.IntegrityError, match="NOT NULL"):
        db.calistir("INSERT INTO musteriler (ad, email, kayit_tarihi) VALUES (NULL, 'x@ornek.com', '2026-01-01')")


@pytest.mark.parametrize("fiyat", [0, -10])
def test_urun_fiyati_pozitif_olmali(db, fiyat):
    with pytest.raises(sqlite3.IntegrityError, match="CHECK"):
        db.calistir("INSERT INTO urunler (ad, fiyat, stok) VALUES ('Deneme', ?, 5)", (fiyat,))


def test_stok_negatif_olamaz(db):
    with pytest.raises(sqlite3.IntegrityError, match="CHECK"):
        db.calistir("UPDATE urunler SET stok = -1 WHERE id = 1")


def test_gecersiz_siparis_durumu_reddedilir(db):
    with pytest.raises(sqlite3.IntegrityError, match="CHECK"):
        db.calistir("UPDATE siparisler SET durum = 'KAYBOLDU' WHERE id = 1")


def test_urun_adi_benzersiz_olmali(db):
    with pytest.raises(sqlite3.IntegrityError, match="UNIQUE"):
        db.calistir("INSERT INTO urunler (ad, fiyat, stok) VALUES ('Kupa', 99, 1)")


def test_olmayan_urune_kalem_eklenemez(db):
    with pytest.raises(sqlite3.IntegrityError, match="FOREIGN KEY"):
        db.calistir("INSERT INTO siparis_kalemleri (siparis_id, urun_id, adet, birim_fiyat) VALUES (1, 999, 1, 10)")


def test_olmayan_musteriye_siparis_eklenemez(db):
    with pytest.raises(sqlite3.IntegrityError, match="FOREIGN KEY"):
        db.calistir("INSERT INTO siparisler (musteri_id, tarih) VALUES (999, '2026-08-01')")


def test_siparisi_olan_musteri_silinemez(db):
    with pytest.raises(sqlite3.IntegrityError, match="FOREIGN KEY"):
        db.calistir("DELETE FROM musteriler WHERE id = 1")


def test_siparis_silinince_kalemleri_de_silinir(db):
    db.calistir("DELETE FROM siparisler WHERE id = 1")
    kalan = db.tek_deger("SELECT COUNT(*) FROM siparis_kalemleri WHERE siparis_id = 1")
    assert kalan == 0


@pytest.mark.xfail(reason="HATA-001: musteriler.email sütununda UNIQUE kısıtı yok", strict=True)
def test_ayni_email_ile_ikinci_musteri_eklenemez(db):
    with pytest.raises(sqlite3.IntegrityError, match="UNIQUE"):
        db.calistir("INSERT INTO musteriler (ad, email, kayit_tarihi) VALUES ('Başka Ayşe', 'ayse@ornek.com', '2026-09-01')")
