"""Prépare la page du jeu pour l'appli : police embarquée, voix native, message d'aide Android."""
import pathlib, sys
ici = pathlib.Path(__file__).parent
h = (ici.parent / "index.html").read_text("utf-8")
def change(a, b):
    global h
    assert h.count(a) == 1, f"introuvable dans index.html : {a[:60]}"
    h = h.replace(a, b)
ext = "U+0100-02BA,U+1E00-1E9F,U+1EF2-1EFF"
css = "".join(
    f"@font-face{{font-family:Fredoka;font-weight:{w};src:url(polices/fredoka-{s}-{w}-normal.woff2){';unicode-range:' + ext if s == 'latin-ext' else ''}}}"
    for s in ("latin", "latin-ext") for w in (500, 600))
change('<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Fredoka:wght@500;600&display=swap">', f"<style>{css}</style>")
change("<script>\n{\nconst $=", '<script src="voix.js"></script>\n<script>\n{\nconst $=')
change("La voix ne démarre pas ici. Vérifiez le volume, ou ouvrez le jeu dans Safari ou Chrome avec une voix française installée.",
       "La voix française ne démarre pas. Installez-la dans les Paramètres du téléphone, à la rubrique Synthèse vocale.")
pathlib.Path(sys.argv[1]).write_text(h, "utf-8")
