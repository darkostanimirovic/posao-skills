"""Napravi PDF odluke iz lokalnog JSON fajla."""

import argparse
import json
import os
import re
from datetime import date
from decimal import Decimal
from io import BytesIO
from pathlib import Path

from reportlab.lib.pagesizes import A4
from reportlab.lib.utils import ImageReader, simpleSplit
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont, TTFError
from reportlab.pdfgen.canvas import Canvas


def novac(iznos):
    return f"{iznos:,.2f}".translate(str.maketrans(",.", ".,")) + " RSD"


def tekst(vrednost):
    if not isinstance(vrednost, str) or not vrednost.strip() or not vrednost.isprintable():
        raise ValueError("Unesite tekst u jednom redu za svako obavezno polje.")
    return vrednost.strip()


def odluka(podaci, direktorijum):
    def putanja(kljuc):
        return direktorijum / Path(tekst(podaci[kljuc])).expanduser()

    try:
        datum = date.fromisoformat(tekst(podaci["datum"]))
    except ValueError:
        raise ValueError("Unesite datum odluke u obliku GGGG-MM-DD.") from None
    godina = str(podaci.get("godina", datum.year))
    if not re.fullmatch(r"[1-9][0-9]{3}", godina):
        raise ValueError("Unesite četvorocifrenu godinu isplate.")
    deca = podaci["deca"]
    if not isinstance(deca, list) or not deca:
        raise ValueError("Unesite listu sa najmanje jednim detetom.")
    imena = [tekst(ime) for ime in deca]
    iznos = str(podaci["iznos_po_detetu_rsd"])
    if not re.fullmatch(r"[0-9]{1,12}(?:\.[0-9]{1,2})?", iznos) or Decimal(iznos) <= 0:
        raise ValueError("Očekuje se pozitivan iznos u RSD sa najviše dve decimale.")
    iznos = Decimal(iznos)

    fontovi = [
        Path("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"),
        Path("/System/Library/Fonts/Supplemental/Arial.ttf"),
        Path("C:/Windows/Fonts/arial.ttf"),
    ]
    font = next((p for p in fontovi if p.is_file()), None)
    if "font_ttf" in podaci:
        font = putanja("font_ttf")
    if not font:
        raise ValueError("Navedite putanju font_ttf do fonta sa srpskim slovima.")
    slova = TTFont("Odluka", str(font))
    pdfmetrics.registerFont(slova)
    izlaz = BytesIO()
    pdf = Canvas(izlaz, pagesize=A4)
    pdf.setTitle("Odluka o isplati za paketiće")
    sirina, visina = A4
    margina = 65
    prostor = sirina - 2 * margina
    y = visina - margina

    def ispisi(sadrzaj, velicina=12):
        nonlocal y
        if any(not slova.face.charToGlyph.get(ord(c)) for c in sadrzaj):
            raise ValueError("Izabrani font ne podržava sva slova. Promenite font_ttf.")
        pdf.setFont("Odluka", velicina)
        for red in simpleSplit(sadrzaj, "Odluka", velicina, prostor):
            if pdf.stringWidth(red) > prostor:
                raise ValueError("Preduga reč u tekstu odluke.")
            y -= velicina + 6
            pdf.drawString(margina, y, red)

    def slika(kljuc, sirina, visina):
        put = putanja(kljuc)
        if not put.is_file():
            raise ValueError(f"Proverite lokalnu putanju za {kljuc}.")
        img = ImageReader(str(put))
        pdf.drawImage(img, margina, y - visina, sirina, visina,
                      preserveAspectRatio=True, anchor="w", mask="auto")

    if "memorandum_png" in podaci:
        slika("memorandum_png", prostor, 72)
        y -= 80
    ispisi(tekst(podaci["firma"]), 14)
    y -= 40
    ispisi("ODLUKA O ISPLATI ZA PAKETIĆE", 16)
    y -= 16
    if len(imena) == 1:
        ispisi(f"Odobrava se isplata od {novac(iznos)} na ime novogodišnjeg "
               f"i božićnog paketića za {godina}. godinu.")
        ispisi(f"Dete – {imena[0]}")
    else:
        ispisi(f"Odobrava se isplata od {novac(iznos)} po detetu na ime "
               f"novogodišnjih i božićnih paketića za {godina}. godinu.")
        y -= 8
        for broj, ime in enumerate(imena, 1):
            ispisi(f"{broj}. {ime}")
        y -= 8
        ispisi(f"Ukupan iznos za isplatu je {novac(iznos * len(imena))}.")
    y -= 28
    ispisi(f"{datum.day}. {datum.month}. {datum.year}.")
    y -= 22
    if "potpis_png" in podaci:
        slika("potpis_png", 144, 54)
    y -= 54
    ispisi(tekst(podaci["potpisnik"]))
    ispisi(tekst(podaci["funkcija"]), 11)
    if y < margina:
        raise ValueError("Odluka ne staje na jednu stranu. Podelite spisak dece.")
    pdf.save()
    return izlaz.getvalue()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("ulaz", type=Path)
    parser.add_argument("pdf", type=Path)
    args = parser.parse_args()
    try:
        podaci = json.loads(args.ulaz.read_text(encoding="utf-8"), parse_float=Decimal)
        if not isinstance(podaci, dict):
            parser.error("Ulaz mora biti JSON objekat.")
        dokument = odluka(podaci, args.ulaz.parent)
        with open(args.pdf, "xb", opener=lambda p, flags: os.open(p, flags, 0o600)) as fajl:
            fajl.write(dokument)
    except KeyError as exc:
        parser.error(f"Nedostaje polje {exc}.")
    except FileExistsError:
        parser.error("Izlazni fajl već postoji. Izaberite novo ime.")
    except (OSError, ValueError, TTFError) as exc:
        parser.error(str(exc))
