"""Fachlicher Inhalt der Nervenkarte (von Hand, abgeleitet aus Vorlagen, 80 % der rg-Befunde und RH1–RH9).
Station-Nr. = Absatz der Vorlage (0 = Einleitung). „ort“/„muskel“ = Suchmuster für einen Satz, „ohne_ort“ = Aussage, die ohne
Ortsangabe hierher gehört. Reihenfolge der Stationen = proximal → distal. Zahlen (Belege) ergänzt karte_bauen.py."""
import json, os

MUSKELSATZ = r"atroph|verschmächt|verfett|ödem|denervation|echogenit|echoreich|faszikulation|seitensymm|muskulatur (?:unauff|regel|normal|kräft)"


def st(nr, name, ort="", muskel="", ohne_ort="", aeste=(), engstellen=(), muskeln=(), normwert="", diagnose=(), hinweis=""):
    return {"nr": nr, "name": name, "ort": ort, "muskel": muskel, "ohne_ort": ohne_ort, "aeste": list(aeste),
            "engstellen": list(engstellen), "muskeln": list(muskeln), "normwert": normwert, "diagnose": list(diagnose), "hinweis": hinweis}


E = lambda name, syn=(), dia="": {"name": name, "synonyme_hoerfehler": list(syn), "diagnose": dia}

KARTE = {
 "medianus": [
  st(1, "Oberarm, Ellenbeuge, M. pronator teres", r"axill|oberarm|humer|pronator(?!\s+quadr)|lacertus|struthers|ellenbeug|ellbog|ellenbog|epi[ck]ondyl|inteross\w*\s+ant|bi[cz]eps",
     ohne_ort=r"scratch|knochenkontakt", aeste=["N. interosseus anterior"],
     engstellen=[E("M. pronator teres", ["Pronator-Loge", "Lacertus fibrosus"], "Pronator-teres-Syndrom"), E("N. interosseus anterior", ["Interosseus-anterior-Syndrom", "Kiloh-Nevin"], "Interosseus-anterior-Syndrom")]),
  st(2, "Unterarm", r"unterarm(?!musk)"),
  st(3, "Karpaltunnel bis Endäste", r"karpal|carpal|carpi\b|\bcts\b|thenarast|motorische\w*\s+ast|palmaris|hohlhand|endäste|digital|handgelenk|flexorensehn|flexorsehn|retina[ck]ul",
     ohne_ort=r"mm²|querschnitt|verdick|auftreib|eingeengt|einengung|kompress|motil|gleitf|tendovag|bursit|synov|narb|status post|zustand nach|release|gespalten|postoperativ|faszikul|neurom|persist|geteilt|bifid|lumbri\w+\s+(?:im|in den)",
     aeste=["motorischer Thenarast", "R. palmaris", "Nn. digitales palmares"], normwert="< 12 mm²",
     engstellen=[E("Karpaltunnel (Lig. carpi transversum)", ["CTS", "Karpalkanal", "Karpalkanaleingang", "Carpaltunnel", "Retinaculum flexorum"], "Karpaltunnelsyndrom")],
     hinweis="Motilität, Thenarast und faszikuläre Struktur nur im Befund. Tendovaginitis auch ins Ergebnis. Nach OP kein neues Karpaltunnelsyndrom ableiten."),
  st(4, "Muskeln", muskel=r"thenar(?!ast)|lumbri[ck]|handmusk|pronator\s+quadratus|flexor\s+(?:pollicis|digitorum)|abductor\s+pollicis|opponens|unterarmmusk",
     muskeln=["Thenarmuskulatur", "Mm. lumbricales I und II", "M. pronator quadratus", "M. flexor pollicis longus"], diagnose=["Atrophie der vom N. medianus versorgten Muskulatur"]),
 ],
 "ulnaris": [
  st(1, "Oberarm und Sulcus nervi ulnaris", r"axill|oberarm|sulcus|kubital|cubital|septum|osborne|epi[ck]ondyl|tri[cz]eps|an[ck]on\w+|ellbog|ellenbog|retina[ck]ul|köpfen\s+des",
     ohne_ort=r"mm²|querschnitt|verdick|auftreib|kompress|einengung|eingeengt|schnapp|luxat|luxier|vorverlager|status post|release|faszikul|epineur|narb",
     normwert="< 8 bis 9 mm²", engstellen=[E("Sulcus nervi ulnaris", ["Kubitaltunnel", "SNUS"], "Sulcus-nervi-ulnaris-Syndrom"),
       E("Osborne-Ligament/Faszie", ["Osborn-Band", "Retinaculum", "zwischen den Köpfen des M. flexor carpi ulnaris"], "Sulcus-nervi-ulnaris-Syndrom"),
       E("mediales Septum intermusculare", [], ""), E("M. anconeus epitrochlearis (Variante)", ["Anconaeus"], ""), E("Schnappen/Luxation über den Epicondylus medialis", ["Subluxation"], "Luxation des N. ulnaris")],
     hinweis="Luxation = Schnappen: im Befund und als eigener Ergebnispunkt; der Normalsatz zum Schnappen fällt weg."),
  st(2, "Unterarm und R. dorsalis", r"unterarm(?!musk)|r\w*\.?\s+dorsalis|pisiforme", ohne_ort=r"neurom", aeste=["R. dorsalis"]),
  st(3, "Loge de Guyon", r"guyon|losregion|r\w*\.?\s+(?:superfic|profund)|hamat|hohlhand|digital|kleinfinger",
     aeste=["R. superficialis", "R. profundus"], normwert="< 6 mm²", engstellen=[E("Loge de Guyon", ["Loge des Guyon", "Guyon-Loge", "Losregion"], "Guyon-Logen-Syndrom")]),
  st(4, "Muskeln", muskel=r"thenar|lumbri[ck]|add?u[ck]tor\s+pollicis|interossei|interossär|handmusk|flexor\s+carpi\s+uln.*(?:atroph|seitens)|flexor\s+digitorum|unterarmmusk",
     muskeln=["Hypothenarmuskulatur", "Mm. lumbricales III und IV", "M. adductor pollicis", "Mm. interossei"], diagnose=["Atrophie der vom N. ulnaris versorgten Muskulatur"]),
 ],
 "radialis": [
  st(1, "Oberarm und Sulcus nervi radialis", r"axill|oberarm|humer|sulcus|cutaneus\s+(?:brachii|antebr)|plattenosteo", ohne_ort=r"mm²|querschnitt|faszikul|verdick|auftreib|knochen",
     aeste=["N. cutaneus brachii lateralis inferior", "N. cutaneus antebrachii posterior"], normwert="< 6 mm²", engstellen=[E("Sulcus nervi radialis", ["Radialisrinne"], "Läsion des N. radialis im Sulcus")],
     hinweis="„Sulcus nervi radialis“ nie zu „ulnaris“ ändern."),
  st(2, "Aufteilung in der Ellenbeuge", r"aufteilung|teilt\s+sich"),
  st(3, "R. profundus (N. interosseus posterior)", r"profund|inteross\w*\s+post|frohse|supinator(?:log|tun|syn)|recurrens|durch\w*\s+(?:den\s+)?m\w*\.?\s+supinator|strecksehnenfach|verliert\s+sich|leash", aeste=["R. profundus / N. interosseus posterior"],
     engstellen=[E("Frohse-Arkade / Supinatorloge", ["Frosé", "Frose", "Supinatortunnel"], "Supinatorlogensyndrom"), E("A. radialis recurrens", ["Leash of Henry"], "")]),
  st(4, "R. superficialis", r"superfic|wartenberg|radialseitig|tendovagin|dorsum", aeste=["R. superficialis"], engstellen=[E("distaler Unterarm", ["Wartenberg"], "Wartenberg-Syndrom")]),
  st(5, "Muskeln", muskel=r"tri[cz]eps|supinator|brachioradial|extens|unterarmmusk|abductor\s+pollicis",
     muskeln=["M. triceps brachii", "M. brachioradialis", "M. supinator", "Handgelenksextensoren"], diagnose=["Atrophie/Denervationsödem der vom N. radialis versorgten Muskulatur"]),
 ],
 "ischiadicus": [
  st(1, "Foramen infrapiriforme, M. piriformis", r"pirif|glut|außenrotator|obturator|gemell", engstellen=[E("M. piriformis", ["Piriformis", "Foramen infrapiriforme"], "Piriformis-Syndrom")]),
  st(2, "Ischiofemorale Distanz bis Aufteilung", r"ischio-?\s?femoral|quadratus\s+fem|tendin|sehne|oberschenkel(?!musk)|tuber|poplit|teilt\s+sich", ohne_ort=r"verdick|auftreib|mm²|querschnitt|faszikul|narb|neurom|status post|hämatom|raumford|kontinu",
     engstellen=[E("ischiofemorales Impingement", [], "ischiofemorales Impingement"), E("Hamstring-Ansatz am Tuber ischiadicum", ["Hamstring-Tendinose"], "Hamstring-Tendinose")]),
  st(3, "Muskeln", muskel=r"hamstring|bi[cz]eps\s+fem|semi(?:tend|memb)|unterschenkel|muskulatur|gastrocn", muskeln=["Hamstring-Muskulatur (M. biceps femoris, semitendinosus, semimembranosus)"]),
 ],
 "peroneus": [
  st(1, "Abgang bis Collum fibulae", r"collum|caput\s+fib|fibula(?:e|k)|poplit|surae\s+lat|ischiad|knie|peroneus\s+communis", ohne_ort=r"mm²|querschnitt|kompress|einengung|verdick|auftreib|faszikul|ganglion",
     aeste=["N. cutaneus surae lateralis"], normwert="< 13 mm²", engstellen=[E("Collum fibulae", ["Fibulaköpfchen", "Fibulahals", "Fibulatunnel"], "Kompression des N. peroneus am Collum fibulae")]),
  st(2, "R. superficialis", r"superfic|distale\w*\s+fibula|cutaneus\s+dorsalis|durchtritt|faszie", ohne_ort=r"narb|neurom", aeste=["R. superficialis", "N. cutaneus dorsalis medialis", "N. cutaneus dorsalis intermedius"], engstellen=[E("Durchtritt durch die Unterschenkelfaszie", ["Fasziendurchtritt"], "")]),
  st(3, "R. profundus", r"profund|sprunggelenk|\bosg\b|tarsaltun|fußrück|metatars", aeste=["R. profundus"], engstellen=[E("vorderer Tarsaltunnel", ["anteriorer Tarsaltunnel"], "vorderes Tarsaltunnelsyndrom")]),
  st(4, "Muskeln", muskel=r"peron\w*-?\s?(?:und|musk|long|brev)|tibialis\s+ant|unterschenkelmusk|extensor|muskulatur", muskeln=["Mm. peronei", "M. tibialis anterior", "Zehenstrecker, M. extensor digitorum brevis"], diagnose=["Atrophie der vom N. peroneus versorgten Muskulatur"]),
 ],
 "tibialis": [
  st(1, "Fossa poplitea", r"poplit|surae\s+med|kniekehl|baker", aeste=["N. cutaneus surae medialis"], normwert="< 24 mm²"),
  st(2, "Unterschenkel", r"unterschenkel(?!musk)|soleus-?(?:arkade|bogen)|wade"),
  st(3, "Posteriorer Tarsaltunnel", r"tarsaltun|calcane|kalkane|zusatzmusk|muskelbauch|malleol|ferse", ohne_ort=r"mm²|querschnitt|eingeengt|einengung|ganglion|kompress|varize",
     aeste=["Rr. calcanei mediales"], normwert="< 14 mm²", engstellen=[E("posteriorer Tarsaltunnel", ["hinterer Tarsaltunnel"], "Tarsaltunnelsyndrom")]),
  st(4, "Sustentaculum tali (Schnappen)", r"sustentac|tuberculum\s+med", ohne_ort=r"schnapp|flexions-\s+und\s+extens"),
  st(5, "Rr. plantares, Knot of Henry, Morton", r"plantar|henry|morton|metatars|interdig|zehe|digital", ohne_ort=r"neurom|messend", aeste=["R. plantaris medialis", "R. plantaris lateralis"],
     engstellen=[E("Knot of Henry", ["Master Knot"], ""), E("Interdigitalraum (Morton)", ["Morton III/IV"], "Morton-Neurom")]),
  st(6, "Muskeln", muskel=r"gastrocn|soleus|tri[cz]eps\s+surae|flexor\s+(?:digitorum|hallucis)\s+brev|abductor|quadratus\s+plant|fu(?:ß|ss)musk|unterschenkelmusk|muskulatur", muskeln=["dorsale Unterschenkelmuskulatur", "kleine Fußmuskeln (M. abductor hallucis, M. flexor digitorum brevis)"]),
 ],
 "femoralis": [
  st(1, "Leistenband (Kaliber)", r"leistenb|inguinal|psoas|ilia[ck]us|supralig", ohne_ort=r"mm²|querschnitt|verdick|auftreib|faszikul|narb|hämatom"),
  st(2, "Kontinuität und Aufteilung", r"kontinuit|teilt\s+sich|endäste|infralig", ohne_ort=r"neurom|dehiszenz"),
  st(3, "Muskeln", muskel=r"quadri[cz]|vastus|rectus|oberschenkelmusk|sartorius|muskulatur", muskeln=["M. quadriceps femoris (anteriore Oberschenkelmuskulatur)"], diagnose=["Atrophie der anterioren Oberschenkelmuskulatur"]),
 ],
 "cutaneus_femoris_lateralis": [st(1, "Verlauf an der ASIS bis zu den Endästen", r".", ohne_ort=r".", engstellen=[E("Spina iliaca anterior superior (ASIS), Knochenkontakt", ["ASIS", "Leistenband"], "Meralgia paraesthetica")], hinweis="Rein sensibel, kein Muskelabsatz.")],
 "plexus_brachialis": [
  st(1, "Supraclaviculär (Wurzeln, Trunci)", r"supra\w*vi[ck]ul|wurzel|\bc\s?[5-8]\b|\bth\s?1\b|trunc|s[ck]alen|halsripp|stummel|[ck]osto-?korp|tuberculum\s+post|interskal|suprascap|supraspin|\bc7\b", ohne_ort=r"mm²|echogenit|querschnitt",
     engstellen=[E("Skalenuslücke, Hals-/Stummelrippe, costokorpuläres Band", ["Scalenuslücke", "Lig. costocorporale"], "")], hinweis="Kein TOS ableiten, wenn es nicht diktiert ist."),
  st(2, "Infraclaviculär (Faszikuli, costoclaviculärer Raum, Axilla)", r"infra\w*vi[ck]ul|fas[cz]i[ck]ul(?:us|i)\b|[ck]osto-?[ck]la|subclavi|axill|pe[ck]toral|langer|abdu[ck]tion|\btos\b|thorac|serrat", ohne_ort=r"narb|stenose|thromb",
     engstellen=[E("costoclaviculärer Raum", ["kostoklavikulär"], "TOS nur, wenn diktiert"), E("M. pectoralis minor", [], "")]),
  st(3, "Schluss: Nn. supraclaviculares (NB), Kennmuskulatur", r"nerv\w*\s+supra\w*vi[ck]ul\w*ares|kennmusk", muskel=r"delto|bi[cz]eps|brachioradial|tri[cz]eps|thenar|kennmusk|extens|lumbri|infraspin|armmusk", ohne_ort=r"neurom|faszikulation",
     muskeln=["C5 M. deltoideus", "C6 M. biceps brachii / brachioradialis", "C7 M. triceps brachii", "C8/Th1 Thenar, Hypothenar"], hinweis="Die Vorlage hat keinen Muskelabsatz; Georg schreibt die Kennmuskeln als eigenen Absatz an den Schluss."),
 ],
 "plexus_cervicalis": [
  st(1, "Mm. scaleni, M. sternocleidomastoideus, Punctum nervosum", r"s[ck]alen|sternocl|punctum"), st(2, "Obere HWS", r"facett|hws|osteoph"),
  st(3, "Aszendierende Äste C2–C3", r"aszend|auricul|occipit|transvers|c2"), st(4, "Deszendierende Äste C3–C4", r"deszend|supra\w*vi[ck]ul"),
  st(5, "N. phrenicus", r"phreni|zwerchf"), st(6, "Hoffmann-Tinel", r"tinel|hoffmann")],
 "pudendus": [st(1, "Gluteal: Lig. sacrospinale/sacrotuberale, M. obturator internus", r".", ohne_ort=r".", engstellen=[E("zwischen Lig. sacrospinale und Lig. sacrotuberale", ["Alcock-Kanal"], "Pudendusneuralgie nur, wenn diktiert")])],
 "iliohypogastricus_ilioinguinalis": [
  st(1, "Inguinalregion, Leistenkanal", r"inguinal(?!is)|leiste|genitofem|hernie|pressversuch|kremaster", ohne_ort=r"narb", engstellen=[E("Leistenkanal, Narbe nach Hernien-OP", [], "")]),
  st(2, "Seitliche Bauchmuskulatur", r"entlang\s+des\s+nervus\s+ilio|seitlich", muskel=r"bauchmusk|obliqu|transversus", ohne_ort=r"neurom")],
}

# häufigste Nerven ohne eigene Vorlage: ein freier Befundabsatz, eigener Titel; Stationen nur zur Orientierung
OHNE_VORLAGE = {
 "saphenus": {"stationen": ["Oberschenkel / Adduktorenkanal", "R. infrapatellaris am Knie", "Unterschenkel bis Innenknöchel"], "muskeln": [], "diagnose": ["Neurom oder Narbe, oft R. infrapatellaris nach Knie-OP"]},
 "digitalis": {"stationen": ["Hohlhand bzw. Mittelfuß", "Finger bzw. Zehe (radial-/ulnarseitig)"], "muskeln": [], "diagnose": ["Neurom, Durchtrennung, Narbe; Morton-Neurom am Fuß"]},
 "suralis": {"stationen": ["Wade (Zusammenschluss der Hautäste)", "distaler Unterschenkel", "Außenknöchel, lateraler Fußrand"], "muskeln": [], "diagnose": ["Neurom, Auftreibung, Narbe"]},
 "genitofemoralis": {"stationen": ["R. femoralis am Leistenband", "R. genitalis im Leistenkanal"], "muskeln": ["M. cremaster"], "diagnose": []},
 "occipitalis": {"stationen": ["M. obliquus capitis inferior", "M. semispinalis capitis", "Hinterhaupt"], "muskeln": [], "diagnose": ["Narbe, Auftreibung"]},
 "cutaneus_antebrachii": {"stationen": ["Oberarm", "Ellenbeuge", "Unterarm"], "muskeln": [], "diagnose": []},
 "plantaris": {"stationen": ["Tarsaltunnel", "R. plantaris medialis / lateralis", "Zehennerven"], "muskeln": ["kleine Fußmuskeln"], "diagnose": []},
}

REGELN = [
 "Georgs Lehrbuch und RH1–RH9 gehen vor Häufigkeit.",
 "Ein Satz mit Ort gehört an diesen Ort; ein Maß gehört zum Ort desselben Satzteils.",
 "Muskelname + Atrophie/Verfettung/Ödem/seitengleich = Muskelabsatz (außer beim Ulnaris Trizeps und Flexor carpi ulnaris als Engstelle).",
 "Ein Satz ohne Ort bleibt beim vorigen Satz; gibt es keinen, entscheidet die Aussage (ohne_ort).",
 "Nie als Notlösung an den Muskelabsatz hängen.",
 "Diagnosen (Syndrom, Atrophie, Neurom, Tendovaginitis, Zustand nach OP) auch ins Ergebnis; Motilität, Thenarast und faszikuläre Struktur nur in den Befund.",
 "Wird ein Befund diktiert, fällt der Normalsatz zur selben Aussage weg, die übrigen bleiben.",
 "Ein im Satz erwähnter anderer Nerv eröffnet keine leere zweite Untersuchung.",
]
