#!/usr/bin/env python3
"""The cards of the home page's slideshow, as card design JSON, one set per language.

    python3 tools/landing/cards/designs.py <PhotoSendrv2>/specs/card-design-json/samples.json out.json

The designs are the app's samples; only the words (and the size of a word that
got longer) change here. Drawn by the app's own code, in a simulator:

    TEST_RUNNER_CARD_SAMPLE_DESIGNS=out.json TEST_RUNNER_CARD_SAMPLE_OUT=<folder>
    TEST_RUNNER_CARD_SAMPLE_PHOTOS=tools/landing/cards/photos
    xcodebuild test … -only-testing:PhotoSendrV2Tests/MCPCardToolsTests/testDrawSamples

then webp.sh. The photos were made for this with a local image model: no one's
pictures, and not the simulator's, which are Apple's.
"""
import copy, json, sys

PHOTO = {"3-poem": 0, "6-label": 1, "1-still": 2, "2-magazine": 3, "4-poster": 4}

WORDS = {
 "en": dict(still=("STILL", "WATER  MOSS  STONE"),
   mag=("Iceland", 74, "VOLUME ONE     SUMMER", "Eleven waterfalls,\ntwo raincoats,\nno signal."),
   poem="the wind\nhad nothing\nto say\nand said it\nall day",
   thanks=("thank\nyou.", 82, "For the flowers, the soup\nand the spare key."),
   wed="TOGETHER WITH\nTHEIR FAMILIES", label=("No. 27", "citrus limon, backyard")),
 "it": dict(still=("CALMA", "ACQUA  MUSCHIO  PIETRA"),
   mag=("Islanda", 74, "VOLUME UNO     ESTATE", "Undici cascate,\ndue impermeabili,\nzero campo."),
   poem="il vento\nnon aveva nulla\nda dire\ne l’ha detto\ntutto il giorno",
   thanks=("grazie\nmille.", 76, "Per i fiori, la zuppa\ne la chiave di scorta."),
   wed="INSIEME ALLE\nLORO FAMIGLIE", label=("N. 27", "citrus limon, giardino")),
 "fr": dict(still=("CALME", "EAU  MOUSSE  PIERRE"),
   mag=("Islande", 74, "VOLUME UN     ÉTÉ", "Onze cascades,\ndeux cirés,\naucun réseau."),
   poem="le vent\nn’avait rien\nà dire\net l’a dit\ntoute la journée",
   thanks=("mille\nmercis.", 68, "Pour les fleurs, la soupe\net le double des clés."),
   wed="AVEC\nLEURS FAMILLES", label=("N° 27", "citrus limon, jardin")),
 "de": dict(still=("STILLE", "WASSER  MOOS  STEIN"),
   mag=("Island", 80, "BAND EINS     SOMMER", "Elf Wasserfälle,\nzwei Regenjacken,\nkein Empfang."),
   poem="der Wind\nhatte nichts\nzu sagen\nund sagte es\nden ganzen Tag",
   thanks=("vielen\nDank.", 72, "Für die Blumen, die Suppe\nund den Ersatzschlüssel."),
   wed="GEMEINSAM MIT\nIHREN FAMILIEN", label=("Nr. 27", "citrus limon, Garten")),
 "es": dict(still=("CALMA", "AGUA  MUSGO  PIEDRA"),
   mag=("Islandia", 68, "VOLUMEN UNO     VERANO", "Once cascadas,\ndos chubasqueros,\ncero cobertura."),
   poem="el viento\nno tenía nada\nque decir\ny lo dijo\ntodo el día",
   thanks=("muchas\ngracias.", 60, "Por las flores, la sopa\ny la llave de repuesto."),
   wed="JUNTO A\nSUS FAMILIAS", label=("N.º 27", "citrus limon, patio")),
 "pt-BR": dict(still=("CALMA", "ÁGUA  MUSGO  PEDRA"),
   mag=("Islândia", 68, "VOLUME UM     VERÃO", "Onze cachoeiras,\nduas capas de chuva,\nsem sinal."),
   poem="o vento\nnão tinha nada\na dizer\ne disse isso\no dia todo",
   thanks=("muito\nobrigado.", 54, "Pelas flores, a sopa\ne a chave reserva."),
   wed="JUNTO COM\nSUAS FAMÍLIAS", label=("Nº 27", "citrus limon, quintal")),
}

base, out = json.load(open(sys.argv[1])), {}
for lang, w in WORDS.items():
    d = copy.deepcopy(base)
    for name, card in d.items():
        if name in PHOTO: card["photos"] = [PHOTO[name]]
        card["design"]["card"]["sides"] = "one"
        card["design"].pop("back", None)
    el = lambda n: d[n]["design"]["front"]["elements"]
    words = lambda n, t: d[n]["design"]["words"].update(greeting=t)
    words("1-still", w["still"][0]); el("1-still")["text.line"]["text"] = w["still"][1]
    words("2-magazine", w["mag"][0]); el("2-magazine")["words"]["type"]["size"] = w["mag"][1]
    el("2-magazine")["text.top"]["text"] = w["mag"][2]; el("2-magazine")["text.deck"]["text"] = w["mag"][3]
    words("3-poem", w["poem"])
    words("4-poster", w["thanks"][0]); el("4-poster")["words"]["type"]["size"] = w["thanks"][1]
    el("4-poster")["text.small"]["text"] = w["thanks"][2]
    el("5-invitation")["text.top"]["text"] = w["wed"]
    # An invented place: the sample's is a real venue.
    el("5-invitation")["text.place"]["text"] = "VILLA DELLE ROSE\nRAVELLO"
    words("6-label", w["label"][0]); el("6-label")["text.sub"]["text"] = w["label"][1]
    out.update({f"{lang}_{n}": c for n, c in d.items()})
json.dump(out, open(sys.argv[2], "w"), ensure_ascii=False, indent=1)
print(len(out), "cards")
