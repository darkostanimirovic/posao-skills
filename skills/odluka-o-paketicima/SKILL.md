---
name: odluka-o-paketicima
description: Pripremi PDF odluke poslodavca u Srbiji o novčanoj isplati za novogodišnje ili božićne paketiće deci zaposlenih. Koristi za zahteve kao što su „odluka za paketiće“, „одлука о пакетићима“ ili „isplata za poklone deci zaposlenih“.
---

# Odluka o paketićima

## 1. Odredi iznos po detetu

Ako korisnik ne navede godinu ili datum, koristi tekuću godinu i današnji datum u Srbiji. Ako navede drugu godinu, utvrdi datum odluke i datum isplate.

- Ako korisnik zada iznos, koristi ga. Ako nije jasno da li je iznos ukupan ili po detetu, pitaj. Ne označavaj zadati iznos kao neoporeziv bez provere.
- Ako iznos nije zadat, prvo na sajtu Poreske uprave potraži `site:purs.gov.rs "Усклађени динарски неопорезиви износи" "поклон деци запослених"` za godinu isplate. U upit ne unosi lične podatke.
- Otvori zvaničnu objavu i proveri red za poklone deci zaposlenih povodom Nove godine i Božića, član 18. stav 1. tačka 8) Zakona o porezu na dohodak građana. Proveri da li objava važi na dan isplate. U januaru može još važiti iznos iz prethodne objave. [Primer objave Poreske uprave](https://www.purs.gov.rs/preduzetnici/pregled-propisa/uputstva/8089/uskladjeni-dinarski-neoporezivi-iznosi-poreza-na-dohodak-gradjana.html) pokazuje gde je taj red.
- Koristi važeći godišnji iznos po detetu. Proveri starosni uslov iz objave. Ako je već bilo isplate po istom osnovu za isto dete te godine, razjasni preostali iznos. Ako ne možeš da potvrdiš iznos ili period primene, zatraži zvaničnu objavu ili konkretan iznos od korisnika. Ne prepisuj iznos iz stare odluke ili primera.

## 2. Prikupi samo potrebne podatke

Za izabranu firmu proveri zahtev, priložene dokumente, lokalna uputstva i dostupnu memoriju. U jednom kratkom pitanju traži samo podatke koji nedostaju ili se razlikuju. Potrebni su naziv firme, datum odluke, imena dece, iznos po detetu, ime i funkcija potpisnika.

Proveri lokalni `AGENTS.md` firme za putanje do memoranduma i potpisa. Bez memoranduma koristi naziv firme. Sliku potpisa dodaj samo ako je korisnik to odobrio za ovu odluku. Ako je traži, a nema je, zatraži PNG. Inače ostavi mesto za ručni potpis.

JMBG izostavi osim ako korisnik traži da se unese. Tada ga preuzmi iz potvrđenog izvora i dodaj uz odgovarajuće ime u listi. Ne čuvaj podatke dece ili potpise u trajnoj memoriji ili repozitorijumu.

## 3. Napravi i proveri PDF

Koristi Python 3 i ReportLab 4 (`python3 -m pip install 'reportlab>=4,<5'` u virtuelnom okruženju). [Primer JSON ulaza](examples/primer.json) koristi izmišljene podatke. Unesi iznos bez separatora hiljada, sa tačkom za decimale. Za više dece sa istim iznosom skripta obračunava zbir. Za različite iznose ili spisak koji ne staje na jednu stranu napravi odvojene odluke. Svako dete uključi samo jednom.

Opciona polja su `memorandum_png` za zaglavlje, `potpis_png` za odobreni potpis i `font_ttf` za font sa srpskim slovima. Putanje iz lokalnog `AGENTS.md` pretvori u apsolutne. Ostale relativne putanje skripta tumači u odnosu na JSON. Polje `godina` dodaj kada se godina isplate razlikuje od godine odluke.

Pokreni skriptu iz direktorijuma veštine. Stvarni ulaz drži privremeno u privatnom direktorijumu van repozitorijuma. PDF sačuvaj na lokaciji korisnika.

```sh
python3 scripts/odluka.py /putanja/do/ulaza.json /putanja/do/odluke.pdf
```

Pregledaj PDF. Proveri čitljivost, imena, datum, iznos po detetu, zbir i potpis. Vrati korisniku PDF i kratko navedi iznos. Ako si koristio zvaničan iznos, priloži link do proverene objave i datum od kada važi. Ne navodi JMBG u odgovoru.
