from fastapi.testclient import TestClient

from api import app

client = TestClient(app)


def noms_trouves(texte):
    response = client.get("/v1/foods/search", params={"q": texte})
    assert response.status_code == 200
    return [aliment["name"].lower() for aliment in response.json()["items"]]


def test_sans_accent():
    assert any("pâté" in nom for nom in noms_trouves("pate campagne"))


def test_boeuf():
    assert noms_trouves("boeuf")
    assert noms_trouves("boeuf") == noms_trouves("bœuf")


def test_debut_de_mot():
    assert noms_trouves("from")


def test_rien_trouve():
    assert noms_trouves("xyzxyz") == []


def test_texte_trop_court():
    response = client.get("/v1/foods/search", params={"q": "a"})
    assert response.status_code == 422