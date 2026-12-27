from import_ciqual import lire_nombre


def test_nombre_avec_virgule():
    assert lire_nombre("4,41") == 4.41


def test_valeur_inconnue():
    assert lire_nombre("-") is None
    assert lire_nombre(None) is None


def test_traces():
    assert lire_nombre("traces") == 0


def test_plus_petit_que():
    assert lire_nombre("< 0,5") == 0.25