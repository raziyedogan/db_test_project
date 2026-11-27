"""
Şema testleri: tablolar, sütunlar, anahtarlar doğru tanımlanmış mı?
"""
import pytest


@pytest.mark.smoke
@pytest.mark.parametrize("tablo", ["musteriler", "urunler", "siparisler", "siparis_kalemleri"])
def test_tablo_var(db, tablo):
    sayi = db.tek_deger(
        "SELECT COUNT(*) FROM sqlite_master WHERE type = 'table' AND name = ?", (tablo,))
    assert sayi == 1


def test_urunler_sutunlari_ve_tipleri(db):
    sutunlar = db.sorgu("PRAGMA table_info(urunler)")
    gercek = {s["name"]: (s["type"], s["notnull"]) for s in sutunlar}
    beklenen = {
        "id":    ("INTEGER", 0),
        "ad":    ("TEXT", 1),
        "fiyat": ("REAL", 1),
        "stok":  ("INTEGER", 1),
    }
    assert gercek == beklenen


@pytest.mark.parametrize("tablo", ["musteriler", "urunler", "siparisler", "siparis_kalemleri"])
def test_birincil_anahtar_id(db, tablo):
    pk_sutunlari = [s["name"] for s in db.sorgu(f"PRAGMA table_info({tablo})") if s["pk"] == 1]
    assert pk_sutunlari == ["id"]


def test_siparis_kalemleri_yabanci_anahtarlari(db):
    fk = db.sorgu("PRAGMA foreign_key_list(siparis_kalemleri)")
    iliskiler = {(f["from"], f["table"], f["to"]) for f in fk}
    assert iliskiler == {
        ("siparis_id", "siparisler", "id"),
        ("urun_id", "urunler", "id"),
    }


def test_yabanci_anahtar_kontrolu_acik(db):
    assert db.tek_deger("PRAGMA foreign_keys") == 1


def test_view_ve_trigger_var(db):
    nesneler = {(s["type"], s["name"]) for s in db.sorgu(
        "SELECT type, name FROM sqlite_master WHERE type IN ('view', 'trigger')")}
    assert ("view", "musteri_ozet") in nesneler
    assert ("trigger", "iptalde_stok_iade") in nesneler
