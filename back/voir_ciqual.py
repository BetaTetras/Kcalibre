from pathlib import Path

from openpyxl import load_workbook

fichier = next(Path("data").glob("*.xlsx"))
classeur = load_workbook(fichier, read_only=True)

for feuille in classeur:
    print("Feuille :", feuille.title)
    lignes = feuille.iter_rows(max_row=2, values_only=True)
    for numero, (titre, exemple) in enumerate(zip(*lignes)):
        print(numero, repr(titre), "->", repr(exemple))