import pytest

from app import magaza
from db.db_helper import DB


@pytest.fixture
def conn():
    """Her test için bellekte sıfırdan bir veritabanı kurar; test bitince kapatır."""
    baglanti = magaza.baglan(":memory:")
    magaza.kur(baglanti)
    yield baglanti
    baglanti.close()


@pytest.fixture
def db(conn):
    """SQL çalıştırmak için yardımcı."""
    return DB(conn)
