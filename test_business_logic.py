"""
İş kuralı testleri: sipariş oluşturma, iptal (trigger) ve rapor view'i.
"""
import pytest

from app import magaza


def stok(db, urun_id):
    return db.tek_deger("SELECT stok FROM urunler WHERE id = ?", (urun_id,))


# ---------- sipariş oluşturma ----------

@pytest.mark.smoke
def test_siparis_olusturulur(conn, db):
    siparis_id = magaza.siparis_olustur(conn, musteri_id=5, kalemler=[(2, 3), (3, 1)])

    siparis = db.sorgu("SELECT * FROM siparisler WHERE id = ?", (siparis_id,))[0]
    assert siparis["musteri_id"] == 5
    assert siparis["durum"] == "HAZIRLANIYOR"
    assert siparis["toplam"] == 3 * 150 + 1 * 400          # 850


def test_siparis_stoktan_duser(conn, db):
    magaza.siparis_olustur(conn, musteri_id=5, kalemler=[(2, 3), (3, 1)])
    assert stok(db, 2) == 97      # 100 - 3
    assert stok(db, 3) == 49      # 50 - 1


def test_siparis_kalemleri_kaydedilir(conn, db):
    siparis_id = magaza.siparis_olustur(conn, musteri_id=5, kalemler=[(2, 3), (3, 1)])
    kalemler = db.sorgu(
        "SELECT urun_id, adet, birim_fiyat FROM siparis_kalemleri WHERE siparis_id = ? ORDER BY urun_id",
        (siparis_id,))
    assert kalemler == [
        {"urun_id": 2, "adet": 3, "birim_fiyat": 150.0},
        {"urun_id": 3, "adet": 1, "birim_fiyat": 400.0},
    ]


def test_stok_yetersizse_hata_verir(conn):
    with pytest.raises(magaza.StokYetersizHatasi):
        magaza.siparis_olustur(conn, musteri_id=5, kalemler=[(5, 5)])     # termos stoğu 2


def test_stogu_sifir_urun_siparis_edilemez(conn):
    with pytest.raises(magaza.StokYetersizHatasi):
        magaza.siparis_olustur(conn, musteri_id=5, kalemler=[(6, 1)])     # değirmen stoğu 0


def test_olmayan_urun_siparis_edilemez(conn):
    with pytest.raises(magaza.UrunBulunamadiHatasi):
        magaza.siparis_olustur(conn, musteri_id=5, kalemler=[(999, 1)])


@pytest.mark.xfail(reason="HATA-002: başarısız siparişte önceki adımlar geri alınmıyor", strict=True)
def test_basarisiz_siparis_hicbir_iz_birakmaz(conn, db):
    """Atomiklik: ya hepsi ya hiçbiri. İkinci kalem hata verince ilk kalemin etkisi de geri alınmalı."""
    siparis_sayisi_once = db.tek_deger("SELECT COUNT(*) FROM siparisler")

    with pytest.raises(magaza.StokYetersizHatasi):
        magaza.siparis_olustur(conn, musteri_id=5, kalemler=[(2, 1), (5, 5)])

    assert stok(db, 2) == 100                                                   # kupa stoğu değişmemeli
    assert db.tek_deger("SELECT COUNT(*) FROM siparisler") == siparis_sayisi_once   # yeni sipariş olmamalı


# ---------- iptal (trigger) ----------

def test_iptal_edilen_siparisin_urunleri_stoga_doner(conn, db):
    # 5 numaralı sipariş: 2 filtre kahve + 1 kupa
    magaza.siparis_iptal(conn, 5)
    assert db.tek_deger("SELECT durum FROM siparisler WHERE id = 5") == "IPTAL"
    assert stok(db, 3) == 52      # 50 + 2
    assert stok(db, 2) == 101     # 100 + 1


def test_iki_kez_iptal_stogu_iki_kez_artirmaz(conn, db):
    magaza.siparis_iptal(conn, 5)
    magaza.siparis_iptal(conn, 5)
    assert stok(db, 3) == 52


def test_iptal_diger_urunleri_etkilemez(conn, db):
    magaza.siparis_iptal(conn, 5)
    assert stok(db, 1) == 10
    assert stok(db, 4) == 20


# ---------- rapor view'i ----------

def test_musteri_ozeti_dogru(db):
    ozet = {s["ad"]: (s["siparis_sayisi"], s["toplam_harcama"])
            for s in db.sorgu("SELECT * FROM musteri_ozet")}
    assert ozet == {
        "Ayşe Yılmaz":  (2, 4000.0),
        "Mehmet Kaya":  (1, 1500.0),
        "Zeynep Demir": (0, 0),          # tek siparişi iptal
        "Can Öztürk":   (1, 950.0),
        "Elif Şahin":   (0, 0),          # hiç siparişi yok
    }


def test_musteri_ozeti_iptalden_sonra_guncellenir(conn, db):
    magaza.siparis_iptal(conn, 5)
    satir = db.sorgu("SELECT * FROM musteri_ozet WHERE ad = 'Can Öztürk'")[0]
    assert (satir["siparis_sayisi"], satir["toplam_harcama"]) == (0, 0)
