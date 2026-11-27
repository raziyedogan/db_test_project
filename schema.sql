-- Mağaza veritabanı şeması
-- İçinde bilerek bırakılmış hata var: docs/hata_raporlari.md

CREATE TABLE musteriler (
    id            INTEGER PRIMARY KEY,
    ad            TEXT    NOT NULL,
    email         TEXT    NOT NULL,          -- HATA-001: UNIQUE kısıtı yok
    sehir         TEXT,
    kayit_tarihi  TEXT    NOT NULL
);

CREATE TABLE urunler (
    id     INTEGER PRIMARY KEY,
    ad     TEXT    NOT NULL UNIQUE,
    fiyat  REAL    NOT NULL CHECK (fiyat > 0),
    stok   INTEGER NOT NULL CHECK (stok >= 0)
);

CREATE TABLE siparisler (
    id          INTEGER PRIMARY KEY,
    musteri_id  INTEGER NOT NULL REFERENCES musteriler(id),
    tarih       TEXT    NOT NULL,
    durum       TEXT    NOT NULL DEFAULT 'HAZIRLANIYOR'
                CHECK (durum IN ('HAZIRLANIYOR', 'KARGODA', 'TESLIM_EDILDI', 'IPTAL')),
    toplam      REAL    NOT NULL DEFAULT 0
);

CREATE TABLE siparis_kalemleri (
    id           INTEGER PRIMARY KEY,
    siparis_id   INTEGER NOT NULL REFERENCES siparisler(id) ON DELETE CASCADE,
    urun_id      INTEGER NOT NULL REFERENCES urunler(id),
    adet         INTEGER NOT NULL CHECK (adet > 0),
    birim_fiyat  REAL    NOT NULL CHECK (birim_fiyat > 0)
);

-- Müşteri başına sipariş sayısı ve toplam harcama (iptal edilenler hariç)
CREATE VIEW musteri_ozet AS
SELECT m.id                        AS musteri_id,
       m.ad                        AS ad,
       COUNT(s.id)                 AS siparis_sayisi,
       COALESCE(SUM(s.toplam), 0)  AS toplam_harcama
FROM musteriler m
LEFT JOIN siparisler s
       ON s.musteri_id = m.id AND s.durum <> 'IPTAL'
GROUP BY m.id, m.ad;

-- Sipariş iptal edilince ürünleri stoğa geri ekle
CREATE TRIGGER iptalde_stok_iade
AFTER UPDATE OF durum ON siparisler
WHEN NEW.durum = 'IPTAL' AND OLD.durum <> 'IPTAL'
BEGIN
    UPDATE urunler
    SET stok = stok + (SELECT SUM(k.adet)
                       FROM siparis_kalemleri k
                       WHERE k.siparis_id = NEW.id AND k.urun_id = urunler.id)
    WHERE id IN (SELECT urun_id FROM siparis_kalemleri WHERE siparis_id = NEW.id);
END;
