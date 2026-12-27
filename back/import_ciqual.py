from pathlib import Path
from xml.etree import ElementTree
import sqlite3

from openpyxl import load_workbook

DOSSIER = Path(__file__).parent / "data"
FICHIER_NOMS = DOSSIER / "alim_2025_11_03.xml"
FICHIER_VALEURS = DOSSIER / "Table Ciqual 2025_ENG_2025_11_03.xlsx"
BASE = Path(__file__).parent / "ciqual.db"

def lire_nombre(texte):
    """Transforme une valeur de Ciqual en nombre, ou None si elle est inconnue."""
    if texte is None:
        return None

    texte = str(texte).strip().replace(",", ".")

    if texte in ("", "-"):
        return None
    if texte == "traces":
        return 0.0
    if texte.startswith("<"):
        return float(texte[1:]) / 2

    return float(texte)

def lire_noms():
    """Renvoie un dictionnaire : code de l'aliment -> nom français."""
    noms = {}
    for aliment in ElementTree.parse(FICHIER_NOMS).iter("ALIM"):
        code = aliment.findtext("alim_code").strip()
        noms[code] = aliment.findtext("alim_nom_fr").strip()
    return noms


def lire_aliments():
    """Renvoie la liste des aliments, avec leurs valeurs pour 100 g."""
    noms = lire_noms()
    feuille = load_workbook(FICHIER_VALEURS, read_only=True)["food composition"]

    aliments = []
    for ligne in feuille.iter_rows(min_row=2, values_only=True):
        if ligne[6] is None:
            continue
        code = str(ligne[6]).strip()
        aliments.append(
            {
                "source_id": code,
                "name": noms[code],
                "kcal": lire_nombre(ligne[10]),
                "protein_g": lire_nombre(ligne[14]),
                "carbs_g": lire_nombre(ligne[16]),
                "fat_g": lire_nombre(ligne[17]),
            }
        )
    return aliments


def simplifier(texte):
    """Remplace les lettres collées, que la recherche ne sait pas séparer."""
    return texte.lower().replace("œ", "oe").replace("æ", "ae")


def creer_base(aliments, chemin):
    """Crée la base SQLite avec les aliments et l'index de recherche."""
    base = sqlite3.connect(chemin)
    base.executescript(
        """
        DROP TABLE IF EXISTS foods;
        DROP TABLE IF EXISTS foods_fts;

        CREATE TABLE foods (
            id INTEGER PRIMARY KEY,
            source TEXT NOT NULL,
            source_id TEXT NOT NULL,
            barcode TEXT,
            name TEXT NOT NULL,
            brand TEXT,
            per_unit TEXT NOT NULL,
            kcal REAL,
            protein_g REAL,
            carbs_g REAL,
            fat_g REAL,
            UNIQUE (source, source_id)
        );

        CREATE VIRTUAL TABLE foods_fts USING fts5(
            name, tokenize = "unicode61 remove_diacritics 2"
        );
        """
    )
    for numero, aliment in enumerate(aliments, start=1):
        base.execute(
            """
            INSERT INTO foods
                (id, source, source_id, name, per_unit, kcal, protein_g, carbs_g, fat_g)
            VALUES
                (:id, 'ciqual', :source_id, :name, 'g', :kcal, :protein_g, :carbs_g, :fat_g)
            """,
            {"id": numero, **aliment},
        )
        base.execute(
            "INSERT INTO foods_fts (rowid, name) VALUES (?, ?)",
            (numero, simplifier(aliment["name"])),
        )
    base.commit()
    base.close()


if __name__ == "__main__":
    aliments = lire_aliments()
    creer_base(aliments, BASE)
    print(len(aliments), "aliments enregistrés dans", BASE.name)