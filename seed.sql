-- Başlangıç verisi

INSERT INTO musteriler (id, ad, email, sehir, kayit_tarihi) VALUES
    (1, 'Ayşe Yılmaz',  'ayse@ornek.com',   'Ankara',   '2026-01-10'),
    (2, 'Mehmet Kaya',  'mehmet@ornek.com', 'İstanbul', '2026-02-05'),
    (3, 'Zeynep Demir', 'zeynep@ornek.com', 'İzmir',    '2026-03-12'),
    (4, 'Can Öztürk',   'can@ornek.com',    'Ankara',   '2026-04-20'),
    (5, 'Elif Şahin',   'elif@ornek.com',   'Bursa',    '2026-06-01');

INSERT INTO urunler (id, ad, fiyat, stok) VALUES
    (1, 'Kahve Makinesi',   2500.00, 10),
    (2, 'Kupa',              150.00, 100),
    (3, 'Filtre Kahve 1kg',  400.00, 50),
    (4, 'Çaydanlık',         900.00, 20),
    (5, 'Termos',            650.00, 2),
    (6, 'Kahve Değirmeni',  1200.00, 0);

INSERT INTO siparisler (id, musteri_id, tarih, durum, toplam) VALUES
    (1, 1, '2026-03-01', 'TESLIM_EDILDI', 2800.00),
    (2, 1, '2026-05-15', 'KARGODA',       1200.00),
    (3, 2, '2026-04-10', 'TESLIM_EDILDI', 1500.00),
    (4, 3, '2026-06-20', 'IPTAL',          650.00),
    (5, 4, '2026-07-02', 'HAZIRLANIYOR',   950.00);

INSERT INTO siparis_kalemleri (siparis_id, urun_id, adet, birim_fiyat) VALUES
    (1, 1, 1, 2500.00),
    (1, 2, 2,  150.00),
    (2, 3, 3,  400.00),
    (3, 4, 1,  900.00),
    (3, 2, 4,  150.00),
    (4, 5, 1,  650.00),
    (5, 3, 2,  400.00),
    (5, 2, 1,  150.00);
