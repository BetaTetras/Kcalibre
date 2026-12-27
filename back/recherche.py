import re
import sqlite3

from import_ciqual import BASE, simplifier


def chercher(texte, limite=20):
    """Renvoie les aliments dont le nom contient tous les mots tapés."""
    mots = re.findall(r"\w+", simplifier(texte))
    if not mots:
        return []

    requete = " ".join(f'"{mot}"*' for mot in mots)

    base = sqlite3.connect(BASE)
    base.row_factory = sqlite3.Row
    lignes = base.execute(
        """
        SELECT source, source_id, barcode, foods.name, brand, per_unit,
               kcal, protein_g, carbs_g, fat_g
        FROM foods_fts
        JOIN foods ON foods.id = foods_fts.rowid
        WHERE foods_fts MATCH ?
        ORDER BY rank
        LIMIT ?
        """,
        (requete, limite),
    ).fetchall()
    base.close()

    return [dict(ligne) for ligne in lignes]