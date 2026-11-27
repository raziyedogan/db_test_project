"""
Mağaza uygulamasının veritabanı katmanı - test edilen kod.

Elle incelemek için:  python -m app.magaza
Bu komut proje klasöründe magaza.db dosyasını oluşturur. Dosyayı
"DB Browser for SQLite" ile açıp tablolara bakabilir, sorgu yazabilirsin.
"""
import sqlite3
from datetime import date
from pathlib import Path

KLASOR = Path(__file__).parent


class StokYetersizHatasi(Exception):
    pass


class UrunBulunamadiHatasi(Exception):
    pass


def baglan(yol=":memory:"):
    """Veritabanına bağlanır. ':memory:' = sadece bellekte, dosya oluşturmaz."""
    conn = sqlite3.connect(yol)
    conn.row_factory = sqlite3.Row               # satırlara sütun adıyla erişim: satir["ad"]
    conn.execute("PRAGMA foreign_keys = ON")     # SQLite'ta yabancı anahtar kontrolü varsayılan olarak kapalı
    return conn


def kur(conn):
    """Tabloları oluşturur ve başlangıç verisini yükler."""
    conn.executescript((KLASOR / "schema.sql").read_text(encoding="utf-8"))
    conn.executescript((KLASOR / "seed.sql").read_text(encoding="utf-8"))
    conn.commit()


def siparis_olustur(conn, musteri_id, kalemler):
    """
    Yeni sipariş oluşturur, stoktan düşer, toplamı hesaplar.
    kalemler: [(urun_id, adet), ...]
    Sipariş id'sini döner.
    """
    # HATA-002: işlem adım adım commit ediliyor. Bir kalemde hata çıkarsa
    # önceki adımlar geri alınmıyor (atomik değil).
    cur = conn.execute(
        "INSERT INTO siparisler (musteri_id, tarih) VALUES (?, ?)",
        (musteri_id, date.today().isoformat()),
    )
    siparis_id = cur.lastrowid
    conn.commit()

    for urun_id, adet in kalemler:
        urun = conn.execute("SELECT fiyat, stok FROM urunler WHERE id = ?", (urun_id,)).fetchone()
        if urun is None:
            raise UrunBulunamadiHatasi(f"Ürün bulunamadı: {urun_id}")
        if urun["stok"] < adet:
            raise StokYetersizHatasi(f"Stok yetersiz: ürün {urun_id}, istenen {adet}, stok {urun['stok']}")

        conn.execute("UPDATE urunler SET stok = stok - ? WHERE id = ?", (adet, urun_id))
        conn.execute(
            "INSERT INTO siparis_kalemleri (siparis_id, urun_id, adet, birim_fiyat) VALUES (?, ?, ?, ?)",
            (siparis_id, urun_id, adet, urun["fiyat"]),
        )
        conn.commit()

    conn.execute(
        """UPDATE siparisler
           SET toplam = (SELECT SUM(adet * birim_fiyat) FROM siparis_kalemleri WHERE siparis_id = ?)
           WHERE id = ?""",
        (siparis_id, siparis_id),
    )
    conn.commit()
    return siparis_id


def siparis_iptal(conn, siparis_id):
    """Siparişi iptal eder. Stok iadesini veritabanındaki trigger yapar."""
    conn.execute("UPDATE siparisler SET durum = 'IPTAL' WHERE id = ?", (siparis_id,))
    conn.commit()


if __name__ == "__main__":
    dosya = KLASOR.parent / "magaza.db"
    dosya.unlink(missing_ok=True)
    baglanti = baglan(dosya)
    kur(baglanti)
    baglanti.close()
    print(f"Oluşturuldu: {dosya}")
