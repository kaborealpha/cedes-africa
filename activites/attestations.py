"""
Génération des documents PDF : attestations de participation et feuilles d'émargement.
Bibliothèque : ReportLab (polices Helvetica intégrées, accents français pris en charge).
"""
import base64
import io
import zipfile
from datetime import timedelta

from django.contrib.staticfiles import finders
from django.urls import reverse
from django.utils import timezone
from reportlab.graphics import renderPDF
from reportlab.graphics.barcode.qr import QrCodeWidget
from reportlab.graphics.shapes import Drawing
from reportlab.lib.colors import HexColor, white
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.utils import ImageReader
from reportlab.pdfgen import canvas

from .models import Parametres

NAVY = HexColor("#0A2E5C")
TEAL = HexColor("#14A37F")
GOLD = HexColor("#E3A008")
GREEN = HexColor("#12B33E")
SLATE = HexColor("#5B6B7F")
LIGHT = HexColor("#EEF2F6")

MOIS = ["", "janvier", "février", "mars", "avril", "mai", "juin", "juillet", "août", "septembre", "octobre",
        "novembre", "décembre"]


def _date_longue(d):
    return f"{'1er' if d.day == 1 else d.day} {MOIS[d.month]} {d.year}"


def _periode(a):
    d, f = a.date_debut, a.date_fin
    if d == f:
        return f"le {_date_longue(d)}"
    if d.year == f.year and d.month == f.month:
        return f"du {'1er' if d.day == 1 else d.day} au {_date_longue(f)}"
    if d.year == f.year:
        return f"du {'1er' if d.day == 1 else d.day} {MOIS[d.month]} au {_date_longue(f)}"
    return f"du {_date_longue(d)} au {_date_longue(f)}"


ARTICLES = {"formation": "à la", "atelier": "à l'", "webinaire": "au", "séminaire": "au", "conférence": "à la"}
NATURES = ["formation", "atelier", "webinaire", "séminaire", "conférence"]


def _intitule(a):
    """Retourne (nature, intitulé) sans répétition : « Formation en Excel avancé » -> ("formation", "Excel avancé").
    Si le titre commence par un type d'activité, c'est ce mot qui sert de nature ; sinon le type de l'activité."""
    titre = a.titre.strip()
    for nature in NATURES:
        for liaison in (" en ", " sur ", " : ", " - ", " "):
            prefixe = nature + liaison
            if titre.lower().startswith(prefixe) and len(titre) > len(prefixe):
                reste = titre[len(prefixe):].strip()
                return nature, reste[:1].upper() + reste[1:]
    return a.get_type_display().lower(), titre


def _tronquer(c, texte, police, taille, largeur):
    if c.stringWidth(texte, police, taille) <= largeur:
        return texte
    while texte and c.stringWidth(texte + "…", police, taille) > largeur:
        texte = texte[:-1]
    return texte.rstrip() + "…"


def _logo():
    chemin = finders.find("img/logo-cedes-africa-web.png")
    return ImageReader(chemin) if chemin else None


def _signature(p):
    if not p.signature_png:
        return None
    try:
        return ImageReader(io.BytesIO(base64.b64decode(p.signature_png)))
    except Exception:
        return None


def _bande(c, x, y0, y1, largeur=14):
    """Bande décorative verticale (motif textile, comme sur les affiches)."""
    couleurs = [GOLD, NAVY, TEAL, NAVY]
    y, i = y0, 0
    while y < y1:
        h = min(12, y1 - y)
        c.setFillColor(couleurs[i % 4])
        c.rect(x, y, largeur, h, stroke=0, fill=1)
        y, i = y + h, i + 1
    c.setFillColor(GOLD)
    c.rect(x + largeur, y0, 3, y1 - y0, stroke=0, fill=1)


def _centre(c, texte, y, police, taille, couleur, l):
    c.setFont(police, taille)
    c.setFillColor(couleur)
    c.drawCentredString(l / 2 + 10, y, texte)


def _ajuster(c, texte, police, taille_max, largeur_max, taille_min=12):
    taille = taille_max
    while taille > taille_min and c.stringWidth(texte, police, taille) > largeur_max:
        taille -= 1
    return taille


def dessiner_attestation(c, inscription, lien_verification, apercu=False):
    a = inscription.activite
    p = Parametres.charger()
    L, H = landscape(A4)

    # fond, cadre et bande
    c.setFillColor(white)
    c.rect(0, 0, L, H, stroke=0, fill=1)
    _bande(c, 0, 0, H, 16)
    c.setStrokeColor(NAVY)
    c.setLineWidth(2.2)
    c.rect(38, 24, L - 62, H - 48, stroke=1, fill=0)
    c.setStrokeColor(GOLD)
    c.setLineWidth(0.8)
    c.rect(44, 30, L - 74, H - 60, stroke=1, fill=0)

    # en-tête : logo et numéro
    logo = _logo()
    if logo:
        lw = 190
        iw, ih = logo.getSize()
        c.drawImage(logo, 66, H - 50 - lw * ih / iw, width=lw, height=lw * ih / iw, mask="auto")
    c.setFont("Helvetica", 9.5)
    c.setFillColor(SLATE)
    numero = inscription.numero_attestation or "APERÇU"
    c.drawRightString(L - 62, H - 60, f"N° {numero}")

    # titre
    _centre(c, "ATTESTATION DE PARTICIPATION", H - 150, "Helvetica-Bold", 30, NAVY, L)
    c.setStrokeColor(GOLD)
    c.setLineWidth(2.5)
    c.line(L / 2 + 10 - 70, H - 163, L / 2 + 10 + 70, H - 163)

    # corps
    _centre(c, "CEDES Africa atteste que", H - 200, "Helvetica", 14, SLATE, L)
    nom = f"{inscription.prenom} {inscription.nom.upper()}"
    _centre(c, nom, H - 240, "Helvetica-Bold", _ajuster(c, nom, "Helvetica-Bold", 30, L - 200), NAVY, L)
    structure = inscription.organisation or ""
    y = H - 262
    if structure:
        _centre(c, structure, y, "Helvetica-Oblique", 11.5, SLATE, L)
        y -= 26
    else:
        y -= 10
    nature, intitule = _intitule(a)
    article = ARTICLES.get(nature, "à la")
    _centre(c, f"a participé {article}{'' if article.endswith(chr(39)) else ' '}{nature}", y, "Helvetica", 14, SLATE, L)
    y -= 32
    _centre(c, f"« {intitule} »", y, "Helvetica-Bold",
            _ajuster(c, f"« {intitule} »", "Helvetica-Bold", 20, L - 220), TEAL, L)
    y -= 28
    details = f"organisée {_periode(a)}"
    if a.modalite == a.Modalite.EN_LIGNE:
        details += f", en ligne{(' (' + a.lieu + ')') if a.lieu else ''}"
    elif a.lieu:
        details += f", à {a.lieu}"
    if a.volume_horaire:
        details += f", pour un volume horaire de {a.volume_horaire} heures"
    details += "."
    _centre(c, details, y, "Helvetica", _ajuster(c, details, "Helvetica", 13, L - 200, 10), SLATE, L)
    if a.formateur:
        y -= 22
        accord = "e" if nature in ("formation", "conférence") else ""
        f = f"{nature.capitalize()} animé{accord} par {a.formateur}" + \
            (f", {a.formateur_titre}" if a.formateur_titre else "") + "."
        _centre(c, f, y, "Helvetica-Oblique", _ajuster(c, f, "Helvetica-Oblique", 11.5, L - 220, 9), SLATE, L)

    # date et lieu de délivrance
    date_emission = timezone.localtime(inscription.attestation_validee_le).date() \
        if inscription.attestation_validee_le else timezone.localdate()
    c.setFont("Helvetica", 11.5)
    c.setFillColor(NAVY)
    c.drawRightString(L - 92, 168, f"Fait à {p.ville_signature or 'Ouagadougou'}, le {_date_longue(date_emission)}")

    # signature
    sig = _signature(p)
    xs = L - 290
    c.setFont("Helvetica-Bold", 11)
    c.drawCentredString(xs + 100, 146, "Pour CEDES Africa")
    if sig:
        iw, ih = sig.getSize()
        h = 58
        w = min(190, h * iw / ih)
        c.drawImage(sig, xs + 100 - w / 2, 78, width=w, height=w * ih / iw, mask="auto")
    c.setStrokeColor(SLATE)
    c.setLineWidth(0.6)
    c.line(xs + 15, 74, xs + 185, 74)
    c.setFont("Helvetica-Bold", 10.5)
    c.drawCentredString(xs + 100, 60, p.signataire_nom or "La Direction")
    if p.signataire_fonction:
        c.setFont("Helvetica", 9.5)
        c.setFillColor(SLATE)
        c.drawCentredString(xs + 100, 48, p.signataire_fonction)

    # QR code de vérification
    if lien_verification:
        qr = QrCodeWidget(lien_verification)
        b = qr.getBounds()
        taille = 72
        d = Drawing(taille, taille, transform=[taille / (b[2] - b[0]), 0, 0, taille / (b[3] - b[1]), 0, 0])
        d.add(qr)
        renderPDF.draw(d, c, 70, 52)
        c.setFont("Helvetica", 8)
        c.setFillColor(SLATE)
        c.drawString(150, 104, "Vérifier l'authenticité de cette attestation :")
        c.setFont("Helvetica", 7.5)
        c.setFillColor(NAVY)
        c.drawString(150, 92, lien_verification[:95])

    # pied
    c.setFont("Helvetica", 7.5)
    c.setFillColor(SLATE)
    pied = "CEDES Africa · Center for Data, Evaluation and Digital Systems"
    if p.email:
        pied += f" · {p.email}"
    if p.telephone:
        pied += f" · {p.telephone}"
    c.drawCentredString(L / 2 + 10, 36, pied)

    if apercu:
        c.saveState()
        c.setFillColor(HexColor("#C0392B"))
        c.setFillAlpha(0.12)
        c.setFont("Helvetica-Bold", 70)
        c.translate(L / 2, H / 2)
        c.rotate(25)
        c.drawCentredString(0, 0, "APERÇU NON VALIDÉ")
        c.restoreState()


def lien_verification(inscription, base):
    if not inscription.attestation_code:
        return ""
    return base + reverse("public:attestation_verifier", args=[inscription.attestation_code])


def pdf_attestation(inscription, base, apercu=False):
    tampon = io.BytesIO()
    c = canvas.Canvas(tampon, pagesize=landscape(A4))
    c.setTitle(f"Attestation de participation - {inscription.nom_complet}")
    c.setAuthor("CEDES Africa")
    dessiner_attestation(c, inscription, lien_verification(inscription, base), apercu=apercu)
    c.showPage()
    c.save()
    return tampon.getvalue()


def nom_fichier(inscription):
    from django.utils.text import slugify
    return f"attestation-{slugify(inscription.prenom + ' ' + inscription.nom)}-{inscription.numero_attestation or 'apercu'}.pdf"


def zip_attestations(inscriptions, base):
    tampon = io.BytesIO()
    with zipfile.ZipFile(tampon, "w", zipfile.ZIP_DEFLATED) as z:
        for i in inscriptions:
            z.writestr(nom_fichier(i), pdf_attestation(i, base))
    return tampon.getvalue()


def pdf_emargement(activite, inscriptions):
    """Feuille d'émargement A4 paysage : une colonne de signature par jour (5 au maximum par page)."""
    tampon = io.BytesIO()
    L, H = landscape(A4)
    c = canvas.Canvas(tampon, pagesize=(L, H))
    c.setTitle(f"Feuille d'émargement - {activite.titre}")
    jours = [activite.date_debut + timedelta(days=k) for k in range(activite.nb_jours)]
    groupes = [jours[i:i + 5] for i in range(0, len(jours), 5)] or [[activite.date_debut]]
    lignes_par_page = 14
    participants = list(inscriptions)
    for groupe in groupes:
        for debut in range(0, max(len(participants), 1), lignes_par_page):
            page = participants[debut:debut + lignes_par_page]
            _bande(c, 0, 0, H, 10)
            logo = _logo()
            if logo:
                iw, ih = logo.getSize()
                c.drawImage(logo, 34, H - 66, width=150, height=150 * ih / iw, mask="auto")
            c.setFillColor(NAVY)
            c.setFont("Helvetica-Bold", 17)
            c.drawString(210, H - 40, "FEUILLE D'ÉMARGEMENT")
            c.setFont("Helvetica-Bold", 11.5)
            c.drawString(210, H - 58, activite.titre[:90])
            c.setFont("Helvetica", 9.5)
            c.setFillColor(SLATE)
            info = f"{_periode(activite).capitalize()}"
            if activite.horaire:
                info += f" · {activite.horaire}"
            info += f" · {activite.get_modalite_display()}" + (f" ({activite.lieu})" if activite.lieu else "")
            if activite.formateur:
                info += f" · Formateur : {activite.formateur}"
            c.drawString(210, H - 73, info[:150])

            # tableau
            x0, y0 = 34, H - 100
            col = [28, 190, 150, 105]
            reste = L - 34 - x0 - sum(col)
            col += [reste / len(groupe)] * len(groupe)
            entetes = ["N°", "Nom et prénom", "Structure", "Téléphone"] + \
                      [f"{['Lun','Mar','Mer','Jeu','Ven','Sam','Dim'][j.weekday()]} {j:%d/%m}" for j in groupe]
            hl = 30
            c.setFillColor(NAVY)
            c.rect(x0, y0 - 22, sum(col), 22, stroke=0, fill=1)
            c.setFillColor(white)
            c.setFont("Helvetica-Bold", 9)
            x = x0
            for w, t in zip(col, entetes):
                c.drawString(x + 5, y0 - 15, t)
                x += w
            c.setStrokeColor(HexColor("#CBD5E1"))
            c.setLineWidth(0.6)
            for n in range(lignes_par_page):
                yb = y0 - 22 - (n + 1) * hl
                if n % 2:
                    c.setFillColor(LIGHT)
                    c.rect(x0, yb, sum(col), hl, stroke=0, fill=1)
                c.setFillColor(NAVY)
                c.setFont("Helvetica", 9)
                if n < len(page):
                    i = page[n]
                    vals = [str(debut + n + 1), i.nom_complet, i.organisation or "", i.telephone]
                    x = x0
                    for w, v in zip(col, vals):
                        c.drawString(x + 5, yb + 11, _tronquer(c, v, "Helvetica", 9, w - 10))
                        x += w
                c.line(x0, yb, x0 + sum(col), yb)
            x = x0
            for w in col + [0]:
                c.line(x, y0, x, y0 - 22 - lignes_par_page * hl)
                x += w
            c.line(x0, y0, x0 + sum(col), y0)
            c.setFont("Helvetica", 8)
            c.setFillColor(SLATE)
            c.drawString(x0, 22, "CEDES Africa · Center for Data, Evaluation and Digital Systems")
            c.drawRightString(L - 34, 22, f"Visa du formateur : ____________________")
            c.showPage()
    c.save()
    return tampon.getvalue()
