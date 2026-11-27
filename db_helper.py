"""
Testlerin SQL çalıştırmak için kullandığı yardımcı sınıf.
Bağlantı ve satır dönüştürme ayrıntıları burada; testler sadece SQL yazar.
"""


class DB:
    def __init__(self, conn):
        self.conn = conn

    def sorgu(self, sql, params=()):
        """SELECT çalıştırır, satırları sözlük listesi olarak döner."""
        return [dict(satir) for satir in self.conn.execute(sql, params).fetchall()]

    def tek_deger(self, sql, params=()):
        """Tek bir değer döndüren sorgular için: SELECT COUNT(*) ... gibi."""
        satir = self.conn.execute(sql, params).fetchone()
        return None if satir is None else satir[0]

    def calistir(self, sql, params=()):
        """INSERT / UPDATE / DELETE çalıştırır ve kaydeder."""
        self.conn.execute(sql, params)
        self.conn.commit()
