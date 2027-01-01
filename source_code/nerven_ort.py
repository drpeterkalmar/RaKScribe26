"""Nervensonographie: jede Aussage in den Absatz ihrer anatomischen Stelle (kaiscribe-nerven-diagnose-n3, Georg Riegler 31.12.2026: „Du
mischt alles durcheinander“). Nur Übung; Ordi und kp unverändert. Gilt für alle Nervenvorlagen der Nervenkarte (nerven_karte.py).

1. zerlegen(): ein Diktatsatz wird an neuen Aussagen getrennt (Nervenbefund, Muskelbefund, Zustand nach OP); eine Diagnose am Satzende
   („wie bei geringgradiger Axonotmesis“) kommt nur ins Ergebnis.
2. Die Karte nennt die Station; der Befund steht dort vor dem Normalsatz, dem er widerspricht. Dieser Normalsatz wird mit „ansonsten“
   gefasst oder fällt weg (NORMAL), alle anderen Absätze bleiben Zeichen für Zeichen.
3. Ergebnis: Nervenbefunde und Diagnosen in der Reihenfolge des Diktats, Muskeln zuletzt; ist die Diagnose diktiert, steht die reine
   Beschreibung (Verdickung, Querschnitt, Faszikel) nur im Befund.
4. Nennt ein Satz eine Stelle eines anderen Nervs, bleibt das Wort stehen und es kommt ein Hinweis neben den Befund.
Grad, Seite und Zahl werden nie ergänzt. Tests: tests/offline/test_nerven_ort.py (je Station ein Fall), Soll-Fälle NC-*."""
from __future__ import annotations

import contextvars
import re

import nerven_karte as nk
import nervensono as ns

_K = re.I
ORT_FREMD = "„{ort}“ liegt nicht am {nerv} – steht wie diktiert im Befund, Stelle bitte prüfen"
AM_SCHLUSS = "„{s}“ – gehört nicht zu {nerv}, steht am Ende des Befunds"
OHNE_ORT = "„{s}“ – Stelle nicht diktiert, steht am Ende des Befunds, bitte prüfen"
_GRADW = (r"(?:(?:gering|mäßig|mässig|mittel|hoch|leicht|schwer)(?:gradig)?-?\s+bis\s+)?(?:geringst|gering|mäßig|mässig|mittel|mittelschwer|hoch|leicht|schwer|höher|"
          r"stark|deutlich|diskret|minimal|marginal|ausgeprägt|beginnend|moderat|erheblich|massiv)(?:gradig)?(?:e[rsnm]?)?")
_ADJ = r"(?:[a-zäöüß-]+(?:e|er|es|en|em)\s+)"
_MUSKEL_HW = r"(?:\w*atrophie(?:zeichen)?|verschmächtigung\w*|(?:fettige\s+)?degeneration|\w*verfettung\w*|denervation\w*|(?:muskel|denervations)\w*ödem\w*|echogenitätssteigerung\w*|faszikulation\w*)"
_NERV_HW = (r"(?:verdickung|auftreibung|schwellung|einengung|kompression|druckläsion|läsion|neurom|narbe|narbenbildung|vernarbung|motilitätsstörung|kalibersprung|ganglion|"
            r"durchtrennung|kontinuitätsunterbrechung|tendovaginitis|tenosynovitis|tendinose|luxation|subluxation|schnappen|hämatom|nervenödem)\w*")
_MUSKEL = (r"(?:m\.|mm\.|musculus|musculi|muskel|\w*muskulatur|\w*muskeln?|handgelenksextensoren|handgelenksstrecker|hüftaußenrotatoren)")
_DIAG_HW = (r"(?:axonotmes\w*|axonotmet\w*|neur[ao]prax\w*|neurotmes\w*|\w*syndrom\w*|\w*neuropathie\w*|\w*neuritis|meralgi\w*|nervenläsion\w*|druckläsion\w*|"
            r"\w*neuralgi\w*|tos)")
_SCHNITT = re.compile(
    r"\s*[,;]\s*(?:und\s+|sowie\s+|dabei\s+|außerdem\s+|zusätzlich\w*\s+)?(?=(?:" + _GRADW + r"\s+)?" + _ADJ + r"{0,3}(?:" + _MUSKEL_HW + "|" + _NERV_HW + r")(?![a-zäöüß]))"
    r"|\s*[,;]\s*(?=(?:kein|keine)\s)"
    r"|\s+(?:und|sowie|außerdem|zusätzlich)\s+(?=(?:(?:" + _GRADW + r"|kein\w*)\s+)?" + _ADJ + r"{0,3}" + _MUSKEL_HW + r"\s+(?:der|des|im|in|an)\s)"
    r"|\s*[,;]\s*(?:und\s+|sowie\s+)?(?=(?:die\s+|der\s+)?" + _MUSKEL + r"\s[^,;]*(?:atroph|verfett|ödem|echoreich|echogen|unauff|regelrecht|seitensymm))", _K)
_MIT_MUSKEL = re.compile(r"\s*,?\s+mit\s+(?:begleitender\s+|konsekutiver\s+|sekundärer\s+)?(?P<x>(?:" + _GRADW + r"\s+)?" + _ADJ + r"{0,2}(?:\w*atrophie|\w*verfettung|\w*ödem)\s+(?:der|des)\s+[^,;]*"
                         + r"(?:m\.|musculus|muskulatur|muskel|extensoren)[^,;]*)$", _K)
_DIAG_ENDE = re.compile(r"\s*,?\s*(?:und\s+)?(?P<w>(?:bild\s+)?wie\s+bei|bild\s+eine[rs]|(?:passend|vereinbar)\s+(?:zu|mit)|im\s+sinne\s+eine[rs]|entsprechend\s+eine[rs]|entspricht\s+eine[rs]|i\.\s?s\.\s+eine[rs])\s+"
                        r"(?P<d>(?:" + _GRADW + r"\s+)?" + _ADJ + r"{0,2}" + _DIAG_HW + r"[^,;]*)", _K)
_DIAG_SATZ = re.compile(r"^(?:(?:es\s+(?:zeigt|besteht)\s+(?:sich\s+)?(?:das\s+)?)?bild|befund\s+vereinbar|v\.\s?a\.|verdacht\s+auf|" + _GRADW + r"\s+)?\s*(?:eine[rs]?\s+|wie\s+bei\s+|mit\s+)*(?:" + _GRADW
                        + r"\s+)?" + _ADJ + r"{0,2}" + _DIAG_HW, _K)
_TOS = re.compile(r"^(?:" + _GRADW + r"\s+)?(?:thora[ck]i[ck][\s-]*outlet\b|tos\b)", _K)
_BESCHREIB = re.compile(r"verdick|auftreib|aufgetrieben|schwell|kaliber|querschnitt|faszik|echogen|hypoechog|echoarm|ödem", _K)
_EIGENER_PUNKT = re.compile(r"neurom|narb|vernarb|kompress|komprim|eingeengt|einengung|ruptur|durchtrenn|kontinuit|ganglion|zyste|tendo|tendin|syndrom|läsion|raumforder|tumor|luxat|schnapp|"
                            r"abriss|konflikt|stenose|rippe|\bband\b|hämatom", _K)
_FASZIKEL = r"\s*(?:,|\bund|\bsowie|\bmit|\bbei)\s+(?:(?:deutlich|vollständig|teils|gering|leicht)\s+)?(?:verwaschene[rnm]?|aufgehobene[rnm]?|verlorene[rnm]?|unscharfe[rnm]?|gestörte[rnm]?|reduzierte[rnm]?)\s+(?:faszikel|faszikul)\w*(?:\s+(?:struktur|textur|zeichnung|binnenstruktur))?"
_OP = re.compile(r"^(?P<k>(?:z\.\s?n\.|st\.\s?p\.|(?:status|zustand)\s+(?:post|nach))\s+[^,;]+?)\s*,?\s+(?P<o>(?:am|im|an\s+der|in\s+der|auf\s+höhe|proximal|distal|knapp)\s.+?\s(?:zeigt|findet|stellt|besteht)\s.+)$", _K)

_ANDERE = re.compile(r"\btractus\b|menis[kc]|kapsul|kapsel|patella|\bbursa|(?:knie|hüft|schulter|sprung|ellbogen|hand)gelenk(?!s?höhe)", _K)      # andere Struktur als der Nerv
_NERV_WORT = re.compile(r"nerv|\bn\.\s|neur|faszik|" + _DIAG_HW, _K)
_MUSKELN_NUR = re.compile(r"^\s*(?:(?:der|die)\s+)?mm?\.\s", _K)
_AM_NERV = re.compile(r"nerv|\bn\.\s|neur|" + _DIAG_HW + r"|verdick|auftreib|aufgetrieb|schwell|einengung|eingeengt|kompress|komprim|kaliber|querschnitt|mm²|faszik|motil|"
                      r"kontinuit|durchtrenn|läsion|dehiszenz|echogen|\bplexus\b", _K)

# Stellen, die nur zu einem Nerv gehören: Muster → Nerven, zu denen sie passen
_FREMD = [(r"sul[ck]us\s+(?:nervi|n\.)\s+ulnaris|osborne\w*|(?:loge\s+de\s+)?guyon\w*|[kc]ubital\s?tunnel\w*", {"ulnaris"}),
          (r"sul[ck]us\s+(?:nervi|n\.)\s+radialis|frohse\W?\s?arkade|supinator\s?(?:loge|tunnel)\w*|wartenberg\w*", {"radialis"}),
          (r"[kc]arpal\s?-?(?:tunnel|kanal)\w*|(?:ligamentum|lig\.)\s+carpi\s+transversum", {"medianus"}), (r"fibula(?:köpfchen|kopf|hals)|collum\s+fibulae", {"peroneus"}),
          (r"(?:posteriore\w*\s+|hintere\w*\s+)tarsal\s?tunnel\w*", {"tibialis"}), (r"(?:musculus|m\.)\s+piriformis|foramen\s+infrapiriforme", {"ischiadicus", "pudendus"})]

_CSA = r"(?:mm²|querschnitt|kaliber|verdick|auftreib|aufgetrieben|schwell|ödem|faszik)"
_SULCUS = r"^(?=.*(?:sul[ck]us|[kc]ubital))(?=.*(?:verdick|auftreib|kompress|komprim|einengung|eingeengt|läsion|syndrom))"
# Nerv → Station → [(Normalsatz-Anfang, Bedingung am diktierten Satz ("" = jede Auffälligkeit, None = nur wenn sonst nichts passt), Ersatz)]
NORMAL = {
    "medianus": {
        1: [(r"Am gesamten Oberarm regelrechtes Kaliber", r"^(?!.*pronator)", "Ansonsten am Oberarm regelrechtes Kaliber des N. medianus ohne Nachweis einer faszikulären oder nervalen Auftreibung."),
            (r"Anatomisch regelrechter Verlauf des Nervs am Musculus pronator", r"pronator|lacertus", "")],
        2: [(r"Am gesamten Unterarm", "", "Ansonsten am Unterarm regelrechtes Kaliber des N. medianus.")],
        3: [(r"Unauffällige Darstellung des Karpaltunnels", "", ""), (r"Der Nervus medianus wird nicht durch", r"eingeengt|einengung|kompress|komprim|carpi|(?:verdick|auftreib|schwell).*(?:[kc]arpal)|(?:[kc]arpal).*(?:verdick|auftreib|schwell)", ""),
            (r"Kein Nachweis einer Tendovaginitis", r"tendovag|synov|bursit", ""), (r"Entlang der Endäste", r"palmaris|endäste|digital", "")]},
    "ulnaris": {
        1: [(r"Am gesamten Oberarm regelrechtes Kaliber", r"oberarm|axill", "Ansonsten am Oberarm regelrechtes Kaliber des N. ulnaris ohne Nachweis einer faszikulären oder nervalen Auftreibung."),
            (r"Anatomisch regelrechter Verlauf des Nervs am Sulcus", r"^(?!.*(?:oberarm|axill|septum))", ""),
            (r"Kein Nachweis einer Nervenkompression am medialen Septum", r"septum|osborne|fle?xor\s+carpi|" + _SULCUS, ""), (r"Die Osborne Faszie", r"osborne|retina[ck]ul|" + _SULCUS, ""),
            (r"Kein Nachweis eines Schnappens", r"schnapp|luxat|luxier", ""), (r"Keine Kompression des Nervs durch die Osborne", r"osborne|tri[cz]eps", "")],
        2: [(r"Am gesamten Unterarm", r"^(?!.*(?:dorsalis|pisiforme))", "Ansonsten am Unterarm regelrechtes Kaliber des N. ulnaris."), (r"Der Ramus dorsalis", r"dorsalis|pisiforme", "")],
        3: [(r"In der Loge de Guyon", r"^(?!.*(?:superfic|profund))", ""), (r"Kein Nachweis einer sekundären", r"guyon|ganglion|zyste|raumforder|kompress|einengung|eingeengt", ""),
            (r"Regelrechte Aufteilung", r"superfic|profund|aufteil", "")]},
    "radialis": {
        1: [(r"Am gesamten Oberarm", r"^(?!.*cutaneus)", "Ansonsten am Oberarm regelrechtes Kaliber des N. radialis."), (r"Entlang des N\. cutaneus", r"cutaneus", "")],
        2: [(r"Regelrechte Aufteilung", "", "")],
        3: [(r"Der Ramus profundus zeigt einen normalen Verlauf", r"ellenbeuge", ""), (r"Ein Nerven-Arterien-Konflikt", r"recurrens|arteri|konflikt|leash|gefäß", ""),
            (r"Kein Nachweis einer höhergradigen Auftreibung", r"frohse|supinator", ""), (r"Beim Verlauf durch den M\. supinator", r"frohse|supinator", ""),
            (r"Am Handgelenk normale", r"handgelenk|strecksehnenfach", ""), (r"Kein Nachweis einer sekundären Nervenaffektion", r"handgelenk|strecksehnenfach", ""),
            (r"Der Ramus profundus zeigt einen normalen Verlauf", None, "Ansonsten normaler Verlauf des Ramus profundus in der Ellenbeuge.")],
        4: [(r"Dieser zeigt über seinen gesamten Verlauf", r"^(?!.*tendovag)", "Dieser zeigt im übrigen Verlauf keine Auffälligkeiten."), (r"Kein Nachweis einer sekundären Nervenaffektion", r"tendovag|affektion", ""),
            (r"Kein Nachweis eines Wartenberg", r"wartenberg|kompress|eingeengt|einengung", "")]},
    "plexus_brachialis": {
        1: [(r"Supraclaviculär regelrechtes Kaliber", "", "Supraclaviculär ansonsten regelrechtes Kaliber der Nervenwurzeln C5 - TH1 und normale Formation in die Trunci."),
            (r"Kein Nachweis einer nervalen Verdickung", _CSA, ""), (r"Unauffällige Nerven-Echogenität", r"echog|echoarm|ödem", ""), (r"Die Kontinuität", r"abriss|durchtrenn|ruptur|ausriss|kontinuit", ""),
            (r"Kein Nachweis einer Stummel", r"rippe", "")],
        2: [(r"Infraclaviculär normale Darstellung", r"infra|fas[cz]i[ck]|" + _CSA, "Infraclaviculär ansonsten normale Darstellung der Faszikuli."), (r"Der costoclaviculäre Raum", r"[ck]osto-?[ck]la", ""),
            (r"Der Musculus subclavius", r"subclavius", ""), (r"In Ruhe und bei Armabduktion", r"stenose|\btos\b|thoracic|abdu[ck]tion|arteri", ""), (r"Im Verlauf Richtung Axilla", r"axill", ""),
            (r"Kein Nachweis einer suspekten perineuralen", r"narb", ""), (r"Seitensymmetrische Darstellung der Pe[ck]toral", r"pe[ck]toral", ""), (r"Kein Nachweis eines Langer", r"langer", ""),
            (r"Infraclaviculär normale Darstellung", None, "Infraclaviculär ansonsten normale Darstellung der Faszikuli.")],
        3: [(r"NB: Kein Nachweis eines Neuroms", r"neurom|supra\w*vi[ck]ul", "")]},
    "plexus_cervicalis": {
        1: [(r"Seitensymmetrische Darstellung des Musculus scalenus", r"s[ck]alen|sternocl", ""), (r"Am Punctum nervosum", r"punctum|narb", "")], 2: [(r"Kein Nachweis höhergradiger", "", "")],
        3: [(r"Die aszendierenden Äste", "", "Die aszendierenden Äste C2-C3 (Nervus auricularis magnus, Nervus occipitalis minor, Nervus transversus colli) ansonsten regelrecht.")],
        4: [(r"Die deszendierenden Äste", "", "Die deszendierenden Äste C3-C4 (Nervi supraclaviculares) ansonsten regelrecht.")], 5: [(r"Der Nervus phrenicus", "", "")], 6: [(r"Entlang der gesamten", "", "")]},
    "ischiadicus": {
        1: [(r"Der N\. ischiadicus zeigt am Foramen", r"^(?!.*(?:hypertroph|geteilt))", ""), (r"Der M\. piriformis sowie", r"(?:m\.|musculus)\s+pirif|hypertroph|außenrot", ""), (r"Kein Nachweis einer Muskelhypertrophie", r"hypertroph", ""),
            (r"Soweit methodisch fassbar", r"geteilt|verl[aä]uf\w*\s+(?:teilweise\s+|zum\s+teil\s+)?durch\s+den|teilt\s+sich", "")],
        2: [(r"Sonomorphologisch stellt sich die ischiofemorale", r"ischio-?\s?femoral", ""), (r"Kein Nachweis einer Atrophie des M\. quadratus", r"quadratus", ""), (r"Kein Nachweis einer Hamstring", r"tendin|hamstring|sehne", ""),
            (r"Kein Nachweis eines Nerven-Sehnen", r"konflikt|kompress|sehne", ""), (r"Am gesamten Oberschenkel", r"^(?!.*(?:ischio-?\s?femoral|quadratus|tendin|teilt))", "Ansonsten am Oberschenkel seitensymmetrisches Kaliber des Nervus."),
            (r"Der Nerv teilt sich", r"teilt\s+sich|teilung", "")]},
    "peroneus": {
        1: [(r"Der Nervus peroneus zeigt einen unauffälligen", r"^(?!.*(?:surae|teilt\s+sich))", "Ansonsten unauffälliger Verlauf des N. peroneus vom Abgang aus dem N. ischiadicus bis distal des Collum fibulae."),
            (r"Unauffälliger Abgang des Nervus cutaneus surae", r"surae", ""), (r"Der Nervus peroneus teilt sich", r"teilt\s+sich|teilung", "")],
        2: [(r"Der Ramus superficialis lässt sich", r"^(?!.*(?:durchtritt|faszie|distale\w*\s+fibula|endäst|cutaneus))", "Der Ramus superficialis lässt sich über seinen gesamten Verlauf verfolgen."),
            (r"Der Durchtritt durch die tiefe", r"durchtritt|faszie", ""), (r"Im weiteren Verlauf kein Nachweis", r"distale\w*\s+fibula|knochen", ""), (r"Entlang der Endäste", r"endäst|cutaneus|neurom", "")],
        3: [(r"Der Ramus profundus in den einsehbaren", r"^(?!.*sprunggelenk)", "Der Ramus profundus in den übrigen einsehbaren Abschnitten mit unauffälligem Verlauf."),
            (r"Kein Nachweis einer sekundären Affektion", r"sprunggelenk|osg|tarsal", "")]},
    "tibialis": {
        1: [(r"Der Nervus tibialis zeigt einen", r"^(?!.*surae)", "Ansonsten unauffälliger Verlauf des N. tibialis vom Abgang aus dem N. ischiadicus bis distal der Fossa poplitea."), (r"Unauffälliger Abgang des Nervus cutaneus surae", r"surae", "")],
        2: [(r"Am gesamten Verlauf am Unterschenkel", "", "Ansonsten am Unterschenkel unauffällige Darstellung des N. tibialis."), (r"Kein Nachweis eines Nerven-Muskel", r"konflikt|kompress|eingeengt|einengung|soleus", "")],
        3: [(r"Am posterioren Tarsaltunnel", r"^(?!.*(?:tendovag|calcane|muskelbauch|zusatzmusk))", ""), (r"Entlang der Rr\. calcanei", r"calcane|kalkane", ""), (r"Kein Nachweis einer Tendovaginitis", r"tendovag|synov", ""),
            (r"Kein Nachweis eines weit nach distal", r"muskelbauch|zusatzmusk|akzessor", ""), (r"Kein Nachweis einer sekundären", r"kompress|eingeengt|einengung|ganglion|zyste|raumforder|varize|sekundär|syndrom", "")],
        4: [(r"Im Flexions- und", "", "")],
        5: [(r"Im weiteren Verlauf nach distal", r"^(?!.*(?:henry|morton))", "Im weiteren Verlauf nach distal stellen sich der Ramus plantaris medialis und lateralis ansonsten unauffällig dar."),
            (r"Kein Nachweis einer Tendovaginitis am Knot", r"henry", ""), (r"Kein Nachweis eines Morton", r"morton", "")]},
    "femoralis": {
        1: [(r"Der Nervus femoralis seitensymmetrisch", "", "Der Nervus femoralis ansonsten seitensymmetrisch.")],
        2: [(r"Der Nervus femoralis in der Kontinuität", r"kontinuit|durchtrenn|ruptur|abriss|dehiszenz", ""), (r"Dieser teilt sich", "", "Dieser teilt sich knapp infraligamentär in seine motorischen und kutanen Endäste.")]},
    "cfl": {
        1: [(r"Der Nervus femoris cutaneus lateralis verläuft", r"verläuft|verlauf", ""), (r"Kein Nachweis eines Nerven-Knochenkontaktes", r"knochen|verläuft|verlauf|über\s+die", ""),
            (r"Der Nerv zeigt auf Höhe der ASIS", _CSA + r"|eingeengt|einengung|kompress|asis|spina|leistenband", ""), (r"Ebendort keine suspekten", r"endäst|sartorius|neurom", ""),
            (r"Der Nerv zeigt auf Höhe der ASIS", None, "")]},
    "pudendus": {
        1: [(r"In diesem Bereich keine", r"^(?!.*(?:obturator|(?:ligament\w*|lig\.)\s+\w+\s+verdickt))", ""), (r"Das Ligamentum sacrospinale", r"(?:ligament\w*|lig\.)[^,]*verdick|verdick\w*\s+des\s+(?:ligament|lig)", ""),
            (r"Der Nervus pudendus ohne", r"intraligament", ""), (r"Der Musculus obturator", r"obturator", "")]},
    "iliohypogastricus": {
        1: [(r"Entlang der Inguinalregion", "", "Ansonsten entlang der Inguinalregion keine Auffälligkeiten."), (r"Kein Nachweis einer Narbenbildung", r"narb", ""), (r"Der Leistenkanal", r"leistenkanal|hernie", "")],
        2: [(r"Die schräge Bauchmuskulatur", r"bauchmusk|obliqu|transversus|atroph", ""), (r"Entlang des Nervus iliohypogastricus", r"^(?!.*atroph)", "Ansonsten entlang des Nervus iliohypogastricus und Nervus ilioinguinalis an der seitlichen Bauchmuskulatur keine Auffälligkeiten.")]},
}
# Vorlage N. saphenus (nervensono.SAPHENUS), nur mit Georgs Antworten
NORMAL_ANTWORTEN = {"saphenus": {
    1: [(r"Im Adduktorenkanal", "", "Ansonsten stellt sich der N. saphenus am Oberschenkel regelrecht dar.")],
    2: [(r"Der Ramus infrapatellaris", "", "Der Ramus infrapatellaris ansonsten unauffällig."), (r"Kein Nachweis eines Neuroms", r"neurom", "")],
    3: [(r"Am Unterschenkel", "", "Ansonsten ist der N. saphenus am Unterschenkel in unauffälliger Weise darstellbar."), (r"Entlang der Endäste", r"endäst|neurom|ast\b|äste", "")]}}
_KOMPATIBEL = re.compile(r"\s*,?\s*(?:und\s+(?:damit\s+)?)?(?:am\s+ehesten\s+)?kompatibel\s+mit\s+(?P<d>(?:\([^()]*\)|[^,;()])+)", _K)
_ZUSATZ = contextvars.ContextVar("nerv_zusatz", default=None)     # Befundsatz → „kompatibel mit …“ für seinen Ergebnispunkt (je einordnen)
TRICEPS_REST = "Ansonsten keine Kompression des Nervs durch die mediale Tricepsmuskulatur bei Armflexion."
_SYMM = " ohne Nachweis einer Echogenitätssteigerung im Sinne einer Denervation oder einer Atrophie."
# Muskelgruppen der Vorlage: Nerv → [(Muster, Name)]; einzelne Muskeln daraus lassen den Normalsatz mit „ansonsten“ stehen
GRUPPEN = {**{k: ns.KENNMUSKELN[k] for k in ("radialis", "ulnaris", "medianus")},
           "ischiadicus": [(r"hamstring\w*muskulatur", "die Hamstring-Muskulatur")], "femoralis": [(r"oberschenkelmuskulatur", "die anteriore Oberschenkelmuskulatur")],
           "peroneus": [(r"peron(?:eal|äal)\w*muskulatur|mm\.\s+peronei|peronealmuskeln", "die Peronealmuskulatur"), (r"unterschenkelmuskulatur", "die anteriore Unterschenkelmuskulatur")],
           "tibialis": [(r"unterschenkelmuskulatur|wadenmuskulatur", "die dorsale Unterschenkelmuskulatur"), (r"fu(?:ß|ss)muskel|fu(?:ß|ss)muskulatur", "die kleinen Fußmuskeln")]}
_MUSKEL_NORMAL = re.compile(r"(?m)(?:Der M\. |Die )[^\n.]*(?:\.[^\n.]*)*?seitensymmetrisch ohne Nachweis einer Echogenitätssteigerung[^\n]*?Atrophie\.")


def _gross(t):
    return t[:1].upper() + t[1:]


def _punkt(t):
    return _gross(" ".join(t.split()).strip(" ,;:.")) + "."


def glaetten(s, nerv=""):
    """Schreibweise wie in den Vorlagen; kein Wort mit Inhalt kommt dazu oder fällt weg."""
    for rx, neu in ((r"\bnervus\b", "N."), (r"\bmusculus\b", "M."), (r"\bmusculi\b", "Mm."), (r"\b([CK]TS|[Kk]arpaltunnel)[\s-]+release\b", r"\1-Release"),
                    (r"\bstatus\s+z\.?\s+(?=post|nach)", "Status "), (r"\bstatus\s+post\b", "Status post"), (r"\bstatus\s+nach\b", "Status post"),
                    (r"(mit\s+(?:noch\s+)?)abgrenzbaren(\s+(?:anteil|rest)\b)", r"\1abgrenzbarem\2"), (r"\bNervenwurzel(\s+C\s?\d\s+(?:und|bis|sowie|-)\s)", r"Nervenwurzeln\1"),
                    (r"\b[ck]osto-?[kc]orp(?:u|o|e)r?(?:o|e)?(?:lär|läre|ral|real|rale|reale|al|ale|eal)(?P<e>es|er|en|em|e)?\b", lambda m: "costokorporeal" + (m.group("e") or "")),
                    (r"(\d\s*mm²)\s+mit\s+(?=verwaschen|aufgehoben|unscharf)", r"\1 mit " if ns.regeln_0101() else r"\1 und ")):
        s = re.sub(rx, neu, s, flags=_K)
    if nerv == "radialis":
        if ns.regeln_0101():                    # Georg 01.01.2027: der Sulcus am Radialis ist der Sulcus nervi radialis
            s = re.sub(r"\b(am|im)\s+sul[ck]us\b(?!\s+(?:nervi|n\.|radialis|ulnaris|bicip))", r"\1 Sulcus nervi radialis", s, flags=_K)
        else:
            s = re.sub(r"\bam\s+sul[ck]us\b", "im Sulcus", s, flags=_K)
        s = re.sub(r"(sulcus\s+(?:nervi|n\.)\s+)ulnaris\s+radialis", r"\1radialis", s, flags=_K)
    return s


_FREI = contextvars.ContextVar("nerv_name", default="")     # Name eines Nervs ohne Vorlage (Karte „frei“)


def _name(nerv):
    if nerv in ("saphenus", "frei"):
        return _FREI.get()
    n = next((x[1] for x in ns.NERVEN if x[0] == nerv), "")
    return n


def _ist_muskel(s, nerv):
    return bool(nk.ist_muskelsatz(s, nerv)) and not re.search(r"\bnerv(?:s|en)?\b|\bn\.\s", re.sub(r"vom\s+n\.\s+\w+\s+versorgte\w*", "", s, flags=_K), _K)


def _nominativ(x):
    """„mit geringer Atrophie der …“ → „geringe Atrophie der …“."""
    f = bool(re.search(r"(?:atrophie|verfettung)\b", x, _K))
    kopf, w = [], x.split()
    while w and not re.match(r"[A-ZÄÖÜ]", w[0]) and not re.search(r"atroph|verfett|ödem", w[0], _K):
        k = w.pop(0)
        kopf.append(re.sub(r"er$", "e", k) if f else re.sub(r"e[mn]$", "es", k))
    return " ".join(kopf + w)


def zerlegen(satz, nerv):
    """Diktatsatz → [(Text, Art)]; Art „befund“ oder „ergebnis“ (Diagnose am Satzende)."""
    s = glaetten(satz, nerv).strip().rstrip(".")
    vor = []
    m = _OP.match(s)
    if m:
        vor, s = [(m.group("k"), "befund")], m.group("o")
    teile, pos = [], 0
    for m in _SCHNITT.finditer(s):
        links = s[pos:m.start()]
        if not links.strip() or s[:m.start()].count("(") > s[:m.start()].count(")") or re.search(r"\b(?:mit|bei|eine[rsnm]?|der|des|durch|ohne|kein\w*)\s*$", links, _K):
            continue
        if not re.search(r"\s[A-ZÄÖÜ]", links.strip()) and re.search(r"e[rsnm]?$", links.strip()) and re.match(r"\s*,", m.group(0)):
            continue                            # „Neu aufgetretene, gering vaskularisierte Narbe“: Eigenschaften desselben Worts
        # „Atrophie der Thenar- und Hypothenarmuskulatur“, „ohne Atrophie und Ödem“: eine Aussage
        if re.match(r"\s+(?:und|sowie)", m.group(0), _K) and (_ist_muskel(links, nerv) or re.search(r"\b(?:ohne|kein\w*)\b[^,;]*$", links, _K)):
            continue
        if re.match(r"\s*,", m.group(0)) and _MUSKELN_NUR.match(links) and not ns.patho(links) or re.match(r"\s*,\s*(?:(?:der|des|die)\s+)?mm?\.\s", s[m.start():], _K) \
                and _ist_muskel(links, nerv) and not ns.patho(re.split(r",|\bund\b|\bsowie\b", s[m.end():])[0]):
            continue                            # Aufzählung von Muskeln mit einer gemeinsamen Aussage
        teile.append(links)
        pos = m.end()
    teile.append(s[pos:])
    aus = []
    for t in teile:
        if not re.search(r"[a-zäöüß]{3}", re.sub(r"\b(?:rechts|links)\b", "", t, flags=_K), _K):
            continue                            # Rest einer Nummerierung („2.“, „1 rechts.“)
        km = _KOMPATIBEL.search(t) if ns.regeln_0101() else None
        if km and t[:km.start()].strip() and ns.patho(t[:km.start()]) and not re.search(r"\b(?:kein\w*|nicht|ohne)\b", t[:km.end()], _K):
            t = t[:km.start()] + t[km.end():]   # „…, kompatibel mit einer Axonotmesis“ ist Beurteilung: nur im Ergebnis, am selben Punkt
            _ZUSATZ.get()[_punkt(t)] = "kompatibel mit " + km.group("d").strip()
        d = _DIAG_ENDE.search(t)
        diag = None
        if d and t[:d.start()].strip() and not re.search(r"\b(?:kein\w*|nicht|ohne)\b", t[:d.end()], _K):
            w = re.sub(r"^(?:im\s+sinne|entsprechend|entspricht|i\.\s?s\.)\s+", "Bild ", d.group("w"), flags=_K)
            w = w if w.lower().startswith("bild") else "Bild " + w
            diag, rest = f"{w} {d.group('d')}", t[d.end():]
            t = t[:d.start()] + rest
        mm = _MIT_MUSKEL.search(t)
        if mm and not _ist_muskel(t[:mm.start()], nerv) and t[:mm.start()].strip() and nk.ist_muskelsatz(mm.group("x"), nerv) \
                and not (ns.antworten() and re.search(_MUSKEL_HW, t[:mm.start()], _K)):      # „Geringe Atrophiezeichen mit Denervationsödem des M. triceps“: ein Befund
            aus += [(t[:mm.start()], "befund"), (_nominativ(mm.group("x")), "befund")]
        elif t.strip(" ,;."):
            aus.append((t, "befund"))
        if diag:
            aus.append((diag, "ergebnis"))
    return [(_punkt(t), a) for t, a in vor + aus if t.strip(" ,;.")]


def _nerv_nennen(s, nerv, im_ergebnis=False):
    """Erstes „des Nervs“ → „des N. radialis“ (der Satz steht allein im Ergebnis bzw. vorn im Absatz)."""
    name = _name(nerv)
    if "am Sulcus nervi radialis" in s and not im_ergebnis and ns.regeln_0101():
        return s                                # der Nerv steht schon im Namen der Stelle
    if name.startswith("N. "):
        s = re.sub(r"^Der\s+Nerv\b(?!\w)", f"Der {name}", s)
    return re.sub(r"\bdes\s+Nervs?\b(?:\s+selbst)?", f"des {name}", s, count=1, flags=_K) if name.startswith("N. ") and name not in s else s


def _seite_dazu(s, seite):
    if not seite or ns.seite_finden(s) or ns.EMPFEHLUNG.get() and ns._EMPF.match(s):
        return s
    m = re.match(r"(?:Der|Die)\s+(?:N\.|Nn\.|Nervi|R\.|Ramus)(?:\s+[a-zäöüß]+(?:us|is|or|ares))+(?=\s)", s)
    if m:                                      # „Der N. phrenicus deutlich verdickt.“ → „Der N. phrenicus rechts deutlich verdickt.“
        return f"{m.group(0)} {seite}{s[m.end():]}"
    if _DIAG_SATZ.match(s) and re.match(r"bild\b", s, _K):       # „Bild wie bei … Axonotmesis des N. peroneus rechts.“
        return f"{s.rstrip(' .')} {seite}."
    m = re.search(r"\s+(?:mit|ohne|bei)\s+(?!Status|Zustand)", s)
    if m and not re.match(r"(?:bei|mit|status|zustand)\b", s, _K):
        return f"{s[:m.start()]} {seite}{s[m.start():]}"
    return f"{s.rstrip(' .')} {seite}."


def muskel_ergebnis(s, nerv):
    """Georg 01.01.2027: „vom N. … versorgt“ wird nie gekürzt; bei der Handmuskulatur steht der untersuchte Nerv dabei, auch wenn er nicht
    mitdiktiert ist. Das Denervationsödem neben einer Atrophie steht nur im Befund."""
    if nerv in ("medianus", "ulnaris"):
        s = re.sub(r"\bder\s+(kleinen\s+)?(handmuskulatur|handmuskeln)\b", lambda m: f"der vom {_name(nerv)} versorgten {(m.group(1) or '').lower()}{_gross(m.group(2).lower())}", s, count=1, flags=_K)
    return re.sub(r"(atrophie\b)\s+(?:mit|und|sowie)\s+(?:" + _GRADW + r"\s+)?(?:" + _ADJ + r")?(?:\w*ödem|denervationszeichen)\s+(?=(?:der|des)\s)", r"\1 ", s, flags=_K)


def kurz(s, seite, nerv):
    """Befundsatz → Ergebnispunkt: ohne Maß, Länge und Faszikelstruktur; Muskelbefund als Diagnose; Seite des Titels dazu."""
    s = ns._erg_ohne_csa(s).rstrip(". ")
    s = re.sub(r",?\s+(?:mit|auf|von)\s+(?:(?:ca\.|circa|etwa|bis\s+zu)\s+)*\d+(?:,\d+)?(?:\s*(?:bis|-|–)\s*\d+(?:,\d+)?)?\s*mm²(?:\s*\([^()]*\))?", "", s, flags=_K)
    m = re.match(r"^(?P<o>(?:am|im|an\s+der|in\s+der|auf\s+höhe|proximal|distal|knapp)\s.+?)\s+(?:zeigt|findet)\s+sich\s+(?:(?:hier|dabei|zusätzlich|nun)\s+)?(?:eine?|einen)\s+(?P<x>.+)$", s, _K)
    if m:
        x = re.sub(r"\s+(?:auf|über)\s+eine[rn]?\s+(?:longitudinalen?\s+)?(?:ausdehnung|länge|strecke|distanz)\s+von\s+\d+(?:,\d+)?\s*(?:mm|cm)\b", "", m.group("x"), flags=_K)
        x = re.sub(r"\s+mit\s+(?:noch\s+)?(?:abgrenzbar|erhalten|einsehbar)\w*\s.*$", "", x, flags=_K)
        i = re.search(r"\s+(?:mit|bei|ohne)\s", x, _K)
        o = m.group("o")[:1].lower() + m.group("o")[1:]
        s = _gross(f"{x[:i.start()]} {o}{x[i.start():]}" if i else f"{x} {o}")
    s = re.sub(_FASZIKEL, "", s, flags=_K)
    s = re.sub(r"\s+ausgehend\s+von\s+.+?(?=\s+mit\s+(?:kompress|einengung|verlager))", "", s, flags=_K)
    if _ist_muskel(s, nerv):
        s = re.sub(r"(\bmit\s+(?:(?:\w+\s+bis|teils|teilweise)\s+)?\w+e)n(\s+)atrophiezeichen", r"\1r\2Atrophie", s, flags=_K)
        s = re.sub(r"atrophiezeichen", "Atrophie", re.sub(r"(?<=\w)atrophiezeichen", "atrophie", s, flags=_K), flags=_K)
        if ns.regeln_0101():
            s = muskel_ergebnis(s, nerv)
        else:
            s = re.sub(r"\s+der\s+(?:vom\s+n\.\s+\w+\s+versorgten\s+)", " der ", s, flags=_K)
        s = re.sub(r"\bder\s+(\w*muskulatur)\s+und\s+(?=\w*muskulatur)", r"der \1 und der ", s, flags=_K)
        s = re.sub(r"\s*,?\s+(?:ohne|bei\s+fehlende[rnm])\s.*$", "", s, flags=_K)
    s = re.sub(r"\s*,\s*(?=(?:im|am)?\s*sul[ck]us\s)(?:im\s+|am\s+)?", " im ", s, flags=_K)
    return _seite_dazu(_punkt(s), seite)


def fremde_stelle(s, nerv):
    """Ortsangabe, die zu einem anderen Nerv gehört → Wortlaut, sonst ""."""
    for rx, zu in _FREMD:
        m = re.search(rx, s, _K)
        if m and nerv not in zu:
            return m.group(0)
    return ""


# Sätze ohne Platz in der Vorlage: Nebenbefund, Therapie, andere Struktur (bei Georg ein eigener Absatz am Ende)
_SCHLUSS = re.compile(r"^\s*(?:NB|nebenbefund\w*)\b|prozedere|verzichtet|zielführend|besprechung|physiotherap|therapieversuch|empf(?:ehl|ohl)|kontrolle in|^\s*folglich\s+aufsuchen|"
                      r"wiedervorstell|bei\s+(?:schmerz|beschwerde)persist|jederzeit\s+möglich", _K)
_STRUKTUR = re.compile(r"erguss|arthros|arthrit|menis[kc]|\btractus\b|patella|rotatorenmansch|ringband|strecksehn|anschopp|leistenhernie|foramen\s+obturat|adductor\s+(?:long|brev|magn)|\b(?:mcp|dip|pip)-?\s?gelenk|weichteilödem|bursa\b|sinus\s+tarsi|fascia\s+thoraco", _K)
_MUSKEL_KLAR = re.compile(r"denervation|muskel-?\s?faszikul|fettige\w*\s+(?:umbau|atroph)|volum[a-zä]*\s?(?:reduktion|verlust|minderung)|atroph(?!\w*\s+(?:des|der)\s+(?:nerv|haut|fett))", _K)   # Muskelaussage auch ohne Muskelnamen
_BEZUG = re.compile(r"(?:medial|lateral|oberhalb|unterhalb|neben|zwischen|anastomos\w*|nahe|abgang|ausgehend|proximal|distal|ventral|dorsal|höhe|sul[ck]us)[^,;.]{0,18}$", _K)
_NAME = re.compile(r"\b(?:nervus|nervi|n\.|nn\.|ram(?:us|i)|r\.|rr\.|plexus)\s+(?P<n>(?!(?:mit|ohne|ist|wird|zeigt|stell\w*|im|am|an|auf|und|in|durch|nicht|bei|nach|links|rechts|teil\w*)\b)[a-zäöüß]{4,}(?:\s+(?!(?:mit|ohne|ist|wird|zeigt|stell\w*|im|am|an|auf|und|sowie|nicht|links|rechts)\b)[a-zäöüß]{4,})*)", _K)
_EIGEN = {"medianus": r"median|inteross\w*\s+ant|palmaris|digital|thenar|recurrens|antebrachii\s+med", "ulnaris": r"ulnar|dorsalis|digital|superfic|profund|antebrachii\s+med",
          "radialis": r"radialis|inteross|cutaneus\s+(?:brachii|antebrachii\s+post)|superfic|profund", "ischiadicus": r"ischiad",
          "peroneus": r"peron|fibular|surae\s+lat|cutaneus\s+dors|superfic|profund|intermed|medialis", "tibialis": r"tibial|plantar|calcan|kalkan|digital|surae\s+med",
          "femoralis": r"^femoralis(?!\s+des)|femoris(?!\s+(?:cut|post))", "cfl": r"cutaneus|lateralis", "plexus_brachialis": r"brachialis|supra\w*vi[ck]|thora[ck]i[ck]us|suprascap|dorsalis\s+scap|wurzel",
          "plexus_cervicalis": r"cervic|zervik|auricul|occipitalis\s+min|transvers|supra\w*vi[ck]|phreni", "pudendus": r"pudend",
          "iliohypogastricus": r"ilio|genitofem|femoralis|genitalis"}
_NEBEN = re.compile(r"hernie|leistenkanal-?\s?lipom|lymphknoten|plantar(?:fas|apo)\w*", _K)      # Nebenbefund ohne Nervbezug


def fremder_nerv(s, nerv):
    """Der Satz handelt von einem anderen Nerv (nicht nur „lateral des N. ulnaris“, „vom N. ulnaris versorgt“) → dessen Name, sonst ""."""
    s = re.sub(r"(?:von|vom)\s+(?:n\.|nervus)\s+\w+(?:\s+und\s+(?:n\.|nervus)\s+\w+)?\s+(?:versorgt|innerviert)\w*", "", s, flags=_K)
    fremd = ""
    for m in _NAME.finditer(s):
        if re.search(_EIGEN.get(nerv, "."), m.group("n"), _K):
            return ""
        if not _BEZUG.search(s[:m.start()]):
            fremd = fremd or m.group(0)
    return fremd


def _am_schluss(s, nerv):
    """→ (gehört an den Schluss, Hinweis nötig)"""
    if _SCHLUSS.search(s):
        return True, False
    if fremder_nerv(s, nerv):
        return True, True
    return bool(_STRUKTUR.search(s) and not _NERV_WORT.search(s) and nerv != "plexus_cervicalis" and nk.station(s, nerv)[1] != "ort"), True


def _saetze(absatz):
    return ns._satz_zerlegen(absatz)


_RAR = re.compile(r"unauff|regelrecht|nachweis|normal|auffällig|gesamt|keine|darstell|nerv|^eine[rsnm]?$|^sowie$|^wobei$|^diese|^etwas$|^dabei$|^jedoch$|^beide|^rechts|^links", _K)


def _einbau(absatz, befunde, regeln, steht=()):
    """Befunde in einen Absatz der Vorlage: vor den ersten Normalsatz, dem sie widersprechen. steht = schon eingesetzte Diktatsätze:
    werden nie ersetzt, der nächste Befund folgt auf sie."""
    da = _saetze(absatz)
    fest = {i for i, x in enumerate(da) if any(ns._satz_ende(x) == ns._satz_ende(y) for y in steht)}
    neu = [None] * len(da)                     # je Normalsatz: None = unverändert, sonst Ersatz
    vor = {}                                   # Stelle → [Befundsätze]
    letzte = max(fest) + 1 if fest else None
    for s in befunde:
        if ns.patho(s):
            passt = [(i, e) for i, x in enumerate(da) for rx, bed, e in regeln if re.match(rx, x) and bed is not None and re.search(bed, s, _K)]
            passt = passt or [(i, e) for i, x in enumerate(da) for rx, bed, e in regeln if re.match(rx, x) and bed is None]
            if ns.antworten() and re.search(r"inteross\w*\s+ant", s, _K) and not re.search(r"oberarm|axill|humer", s, _K):
                passt = [(i, e) for i, e in passt if not da[i].startswith("Am gesamten Oberarm")]     # steht beim Pronator teres
            for i, e in passt:
                if da[i].startswith("Keine Kompression des Nervs durch die Osborne") and ns.regeln_0101() and not re.search(r"tri[cz]eps", s, _K):
                    e = TRICEPS_REST if neu[i] in (None, TRICEPS_REST) else ""      # nur die Osborne Faszie ist betroffen (Georg 01.01.2027)
                neu[i] = e if neu[i] in (None, e) else ""
            stelle = min((i for i, _e in passt), default=letzte if letzte is not None else len(da))
            if letzte is not None and _EBENDORT.match(s) and ns.antworten():
                stelle = letzte                 # „Ebendort …“ steht direkt beim Satz davor
        else:                                  # unauffällig diktiert: statt des Normalsatzes zum selben Ort, sonst am Ende
            w = {x.lower()[:7] for x in re.findall(r"[A-Za-zÄÖÜäöüß]{5,}", s) if not _RAR.search(x)}
            treffer = [(len(w & {x.lower()[:7] for x in re.findall(r"[A-Za-zÄÖÜäöüß]{5,}", y)}), -i) for i, y in enumerate(da) if neu[i] is None and i not in fest]
            n, i = max(treffer, default=(0, 0))
            stelle = letzte if letzte is not None else len(da)
            if n and re.search(r"mm²", s) and not re.search(r"mm²|querschnitt", da[-i], _K):
                stelle = -i + 1                 # reines Maß im Normbereich: der Normalsatz zum Ort bleibt davor stehen
                if da[-i].startswith("Am posterioren Tarsaltunnel") and ns.tarsal_ueber_norm(s):
                    neu[-i] = ""                # ab 16 mm² nicht mehr „regelrecht“ (Georg 01.01.2027)
            elif n:
                neu[-i], stelle = "", -i
        vor.setdefault(stelle, []).append(s)
        letzte = stelle
    aus = []
    for i, x in enumerate(da + [""]):
        aus += vor.get(i, [])
        aus.append(x if i >= len(da) or neu[i] is None else neu[i])
    return " ".join(x for x in aus if x)


def _muskeln(absatz, befunde, nerv, dort=()):
    """Muskelabsatz: Befunde vorn; der Normalsatz nennt nur noch die nicht betroffenen Muskeln. dort = Muskelbefunde, die in einem anderen
    Absatz stehen (beim R. profundus): auch diese Muskeln fehlen dann im Normalsatz."""
    m = _MUSKEL_NORMAL.search(absatz)
    krank = [s for s in befunde if ns.patho(s)]
    text = " ".join(befunde)
    if m is None:
        return (absatz + " " + text).strip()
    krank += [s for s in dort if ns.patho(s)]
    liste, alle = GRUPPEN.get(nerv, []), " ".join(krank)
    betroffen = [n for rx, n in liste if re.search(rx, alle, _K)]
    if re.search(r"kennmusk", alle, _K) and not re.search(r"kennmuskel(?!n)", alle, _K):
        rest = ""                               # die ganze Kennmuskulatur ist betroffen: kein Normalsatz daneben
    elif not krank and not re.search(r"musk|\bmm?\.", text, _K) and not any(re.search(rx, text, _K) for rx, _n in liste):
        return " ".join((absatz[:m.end()] + " " + text + absatz[m.end():]).split())     # „Kein fettiger Umbau.“ ergänzt den Normalsatz
    elif not krank:
        rest = ns._muskel_kette([n for rx, n in liste if not re.search(rx, text, _K)]) + " seitensymmetrisch" + _SYMM if liste and any(
            re.search(rx, text, _K) for rx, _n in liste) and not all(re.search(rx, text, _K) for rx, _n in liste) else ""
    elif betroffen:
        frei = [n for rx, n in liste if n not in betroffen and not re.search(rx, text, _K)]
        rest = ns._muskel_kette(frei) + _SYMM if frei else ""
        if ns.regeln_0101() and len(frei) == 2 and all(x.startswith("der M. ") for x in frei):
            rest = f"Der {frei[0][4:]} und {frei[1][4:]} ansonsten{_SYMM}"      # Wortlaut Georg 01.01.2027
    elif ns.regeln_0101() and nerv in ("medianus", "ulnaris") and re.search(r"handmusk", alle, _K):
        rest = ""                               # Atrophie der Handmuskulatur: kein „ansonsten ohne … Atrophie“ für dieselben Muskeln daneben
    else:                                       # einzelner Muskel aus einer Gruppe („M. tibialis anterior“) bzw. ohne Namen
        rest = re.sub(r"\s+seitensymmetrisch\s+", " ansonsten ", m.group(0))
    hinten = absatz[m.end():]
    if re.search(r"faszikulation", text, _K):
        hinten = re.sub(r"\s*Kein Nachweis von Muskel-Faszikulationen\.", "", hinten)
    return " ".join((absatz[:m.start()] + text + (" " + rest if rest else "") + hinten).split())


def _alle_muskeln(saetze, nerv):
    """Lehrbuch „Kennmuskulatur“: alle Kennmuskeln einzeln mit derselben Aussage diktiert → ein Satz."""
    liste, je = GRUPPEN.get(nerv, []), {}
    for i, s in enumerate(saetze):
        for k, (rx, _n) in enumerate(liste):
            m = re.match(r"\s*(?:(?:der|die|das|m\.|musculus)\s+)*(?:" + rx + r")\w*(?:\s+brachii)?\s+(?P<a>[a-zäöüß][^,;]*?)[\s.]*$", s, _K)
            if m and ns.patho(s):
                je[k] = (i, m.group("a").lower(), m.group("a"))
    if len(liste) < 2 or len(je) != len(liste) or len({a for _i, a, _t in je.values()}) != 1:
        return saetze
    weg = sorted(i for i, _a, _t in je.values())
    satz = f"{ns._muskel_kette([n for _rx, n in liste])} {je[0][2]}."
    return [satz if i == weg[0] else s for i, s in enumerate(saetze) if i == weg[0] or i not in weg]


# Georgs Antworten (kaiscribe-nerven-antworten-n1)
_SCRATCH = re.compile(r"s[ck]rat\w*|[ck]ollaps\w*[\s-]*test", _K)                     # Absatz Oberarm, nie im Ergebnis
_EBENDORT = re.compile(r"^\s*(?:und\s+|sowie\s+)?(?:ebendort|ebenda|dort|hier|an\s+dieser\s+stelle|in\s+diesem\s+(?:bereich|abschnitt))\b", _K)
_AM_PROFUNDUS = re.compile(r"(?:r\w*\.?\s+profundus|inteross\w*\s+post\w*|frohse\S*|supinator-?\s?(?:loge|tunnel))", _K)
_ANSONSTEN_KENN = "Ansonsten die Kennmuskulatur seitensymmetrisch ohne Nachweis einer Echogenitätssteigerung im Sinne einer Denervation oder einer Atrophie."


def _kenn_rest(saetze):
    """Plexus: nach dem diktierten Muskelbefund „Ansonsten die Kennmuskulatur …“ – nicht, wenn nichts krank ist, die ganze Kennmuskulatur
    betroffen ist oder der Arzt den Rest selbst nennt."""
    krank = [s for s in saetze if ns.patho(s)]
    if not krank or re.search(r"\b(?:ansonsten|sonst|übrige\w*|restliche\w*|im\s+übrigen)\b", " ".join(saetze), _K):
        return ""
    ganz = any(re.search(r"kennmusk|armmusk|\bmuskulatur", s, _K) and not re.search(r"\b(?:c|th)\s?\d|\bmm?\.\s|bi[cz]eps|tri[cz]eps|delto|brachiorad|thenar|spinat", s, _K) for s in krank)
    return "" if ganz else _ANSONSTEN_KENN


def einordnen(body, nerv, saetze, seite="", nur_ergebnis=(), steht=(), name=""):
    """→ (Befundtext, Ergebnispunkte Nerv, Ergebnispunkte Muskel, Hinweise, eingesetzte Sätze). saetze = diktierte Sätze des Abschnitts;
    steht = davon schon eingesetzt (Syndrom, Kennmuskeln): sie geben nur noch die Stelle für den folgenden Satz vor."""
    antw = ns.antworten()
    if nerv not in nk.KARTE and not (antw and nk.gibt(nerv)):
        return None
    _FREI.set(name)
    _ZUSATZ.set({})
    frei = nerv == "frei"
    if nur_ergebnis:                            # „Ergebnis: 1. … 2. …“: die diktierte Nummer ist kein Text
        ohne_nr = lambda x: re.sub(r"^\s*\d{1,2}\.\s*(?=[A-ZÄÖÜ]|$)", "", x)   # noqa: E731
        nur_ergebnis = [ohne_nr(x) for x in nur_ergebnis]
        saetze = [y for y in map(ohne_nr, saetze) if y.strip(" .")]
    saetze = _alle_muskeln(saetze, nerv)
    absaetze = ["", body] if frei else body.split("\n\n")
    versatz = -1 if nerv == "plexus_cervicalis" else 0
    ziel, punkte, muskel, hinweise, ein, davor, vorher, nach_muskel = {}, [], [], [], [], None, None, False
    fertig = [(p, a) for s in saetze for p, a in ([(s, "steht")] if s in steht else ([(_punkt(glaetten(s)), "befund")] if frei else zerlegen(s, nerv)) if not _nur(s, nur_ergebnis) else [(_punkt(glaetten(s, nerv)), "ergebnis")])]
    mus = set()                                 # Sätze für den Muskelabsatz
    beschrieben = any(a == "befund" and not _nur_diagnose(p) for p, a in fertig)
    orte_b = {nk.station(p, nerv)[0] for p, a in fertig if a == "befund" and not _nur_diagnose(p) and ns.patho(p) and not _ist_muskel(p, nerv)}
    hinten, mus_dort, letzte_nr = {}, [], None   # Scratch-Test am Absatzende; Muskelbefunde beim R. profundus; Stelle des Satzes direkt davor
    fremd = False                               # letzter Schluss-Satz handelte von einem anderen Nerv
    for p, art in fertig:
        if art == "steht":
            nr, grund = nk.station(p, nerv, davor)
            nach_muskel = grund == "muskel"
            davor = vorher = nr if not nach_muskel and grund != "vorgabe" else davor
            continue
        if len(fertig) == 1 and re.match(r"unauffälliger\s+befund\s+(?:am|der|des|im\s+bereich)\s+(?:n\.|nn\.|nerv|plexus)", p, _K) and not ns.patho(p):
            continue                            # einziger Satz „Unauffälliger Befund am N. …“ = Ergebnis, die Normalsätze bleiben
        if antw and nerv in ("medianus", "ulnaris", "radialis") and _SCRATCH.search(p):
            hinten.setdefault(1, []).append(p)
            ein.append(p)
            continue
        ort = "" if frei else fremde_stelle(p, nerv)
        if ort:
            hinweise.append(ORT_FREMD.format(ort=ort, nerv=_name(nerv)))
        nr, grund = nk.station(p, nerv, davor)
        im_muskel = _ist_muskel(p, nerv)
        am_ast = antw and im_muskel and nerv == "radialis" and (nr == 3 or letzte_nr == 3 and bool(_EBENDORT.match(p)) or bool(_AM_PROFUNDUS.search(p)))
        if am_ast:                              # „beim R. profundus“ bzw. „ebendort“ direkt danach: dort, im Ergebnis ein Muskelbefund
            nr, grund = 3, "ort"
        schluss, melden = _am_schluss(p, nerv) if not im_muskel and not frei else (False, False)
        schluss_fest = schluss and bool(_SCHLUSS.search(p) or fremder_nerv(p, nerv))
        neben = antw and not im_muskel and not frei and not schluss_fest and nerv != "plexus_cervicalis" and not _NERV_WORT.search(p) and bool(_NEBEN.search(p))
        if davor == -1 and grund == "davor" and not fremd and re.search(r"\bnervs?\b|" + _EIGEN.get(nerv, "."), p, _K):
            nr, grund = nk.station(p, nerv, vorher)
        if schluss:
            fremd = bool(fremder_nerv(p, nerv))
        if schluss or davor == -1 and grund == "davor":
            nr, grund = -1, "schluss"
        elif not im_muskel and (nach_muskel or grund != "muskel" and _MUSKEL_KLAR.search(p)) and grund != "ort" and nk.muskelaussage(p) and not _NERV_WORT.search(re.sub(r"(?:de|re)nervation\w*|muskel-?\s?faszikul\w*", "", p, flags=_K)) and nk.muskelabsatz(nerv):
            nr, grund, im_muskel = nk.muskelabsatz(nerv), "muskel", True      # „Kein fettiger Umbau.“ nach dem Muskelsatz
        if antw and not im_muskel and not schluss_fest and davor is not None and grund in ("ort", "muskel") and _EBENDORT.match(p) and nerv != "frei":
            nr, grund = davor, "davor"          # „Ebendort zeigt sich …“: beim zuletzt genannten Ort
        elif neben:
            selbst = nk.station(p if nerv == "iliohypogastricus" and davor is None else re.sub(r"pressversuch", " ", _NEBEN.sub(" ", p), flags=_K), nerv)
            nr, grund = selbst if selbst[1] == "ort" else (davor, "davor") if davor is not None else (-1, "schluss")
        nach_muskel = im_muskel and not am_ast
        letzte_nr = nr
        if art == "befund" and _nur_diagnose(p) and beschrieben and not (grund == "ort" and nr not in orte_b and re.search(r"läsion", p, _K)):
            art = "ergebnis"                    # Diagnose neben einer Beschreibung: nur ins Ergebnis
        if art == "ergebnis":
            x = _nerv_nennen(p, nerv)
            if re.search(r"axonotmes|neur[ao]prax|neurotmes", x, _K) and not re.search(r"\bn\.\s|nerv", x, _K) and _name(nerv).startswith("N. "):
                x = f"{x.rstrip('.')} des {_name(nerv)}."
            punkte.append((nr, "diagnose", kurz(x, seite, nerv)))
            continue
        roh_p = p
        if not im_muskel:
            davor = nr if grund != "vorgabe" else davor
            vorher = davor if davor != -1 else vorher
            p = _nerv_nennen(p, nerv) if nr not in ziel and nerv not in ("medianus", "ulnaris") else p
        if am_ast:
            mus_dort.append(p)
        elif im_muskel:
            mus.add(p)
        if grund == "schluss":
            if schluss and melden and not ort and not (antw and fremd and not ns.krank(p)):
                hinweise.append(AM_SCHLUSS.format(s=p, nerv=_name(nerv)))
        elif ort and grund in ("vorgabe", "aussage") and not im_muskel:
            nr = -1                             # Stelle eines anderen Nervs, hier ohne Entsprechung: ans Ende, Hinweis steht schon
        elif not frei and (grund == "vorgabe" and not _AM_NERV.search(p) or grund in ("vorgabe", "aussage", "davor") and _ANDERE.search(p) and not _NERV_WORT.search(p)) and not im_muskel and ns.patho(p):
            nr = -1                             # weder Stelle noch Nerv genannt („Kleine Zyste.“): wie bisher ans Ende, mit Hinweis
            hinweise.append(OHNE_ORT.format(s=p))
        if nur_ergebnis and any(p in x for x in ziel.values()):
            continue                            # wortgleich in Beschreibung und Ergebnis diktiert: steht schon
        ziel.setdefault(nr, []).append(p)
        ein.append(p)
        zweiter = antw and not im_muskel and not frei and bool(fremder_nerv(p, nerv))
        if (zweiter or frei and re.search(r"unauff|regelrecht|normal", p, _K)) and not ns.krank(p):
            continue                            # „Der N. ulnaris im Sulcus regelrecht.“ neben dem N. medianus: nur Befund
        if ns.patho(p) and not re.match(r"(?:kein|keine|ohne)\b", p, _K) and not re.search(r"motilität|thenarast", p, _K):
            pk = kurz(_nerv_nennen(p, nerv, True) if ns.regeln_0101() and "am Sulcus nervi radialis" in p else p, seite, nerv)
            if _ZUSATZ.get().get(roh_p):
                pk = f"{pk.rstrip(' .')}, {_ZUSATZ.get()[roh_p]}."
            (muskel if im_muskel else punkte).append((nr, "op" if re.match(r"status post|zustand nach|z\.\s?n\.", p, _K) else "zweiter" if zweiter else "befund", pk))
    if mus_dort and not mus and (i := next((i for i, x in enumerate(absaetze) if _MUSKEL_NORMAL.search(x)), None)) is not None:
        absaetze[i] = _muskeln(absaetze[i], [], nerv, mus_dort)
    for nr, liste in sorted(ziel.items(), key=lambda x: (x[0] < 0, x[0])):
        if nr < 0:
            absaetze.append(" ".join(liste))    # eigener Absatz am Ende (Georgs Befunde)
            continue
        k = nr + versatz
        ist_mu = [s for s in liste if s in mus]
        mu_absatz = next((i for i, a in enumerate(absaetze) if _MUSKEL_NORMAL.search(a)), None)
        if len(ist_mu) == len(liste) and mu_absatz is not None and mu_absatz == k:
            schon = [x for x in _saetze(absaetze[k]) if any(ns._satz_ende(x) == ns._satz_ende(y) for y in steht)]
            for x in schon:                     # schon eingesetzter Muskelsatz: bleibt vor den weiteren stehen
                absaetze[k] = " ".join(absaetze[k].replace(x, " ", 1).split())
            absaetze[k] = _muskeln(absaetze[k], schon + liste, nerv, mus_dort)
        elif len(ist_mu) == len(liste) and nerv == "plexus_brachialis" and nr == 3:
            absaetze.append(" ".join(liste + ([_kenn_rest(liste)] if antw and _kenn_rest(liste) else [])))    # die Vorlage hat keinen Muskelabsatz: eigener Absatz am Schluss
        else:
            if antw and ist_mu and nerv == "plexus_brachialis" and nr == 3:     # NB-Satz und Muskeln: die Muskeln in den eigenen Absatz
                liste = [s for s in liste if s not in mus]
                ziel_kenn = " ".join(ist_mu + [x for x in [_kenn_rest(ist_mu)] if x])
            else:
                ziel_kenn = ""
            regeln = (NORMAL.get(nerv) or NORMAL_ANTWORTEN.get(nerv, {})).get(nr, [])
            t = _einbau(absaetze[k], liste, regeln, steht)
            if nerv == "plexus_brachialis" and nr == 3 and not t.startswith("NB:"):
                t = "NB: " + t
            absaetze[k] = t
            if ziel_kenn:
                absaetze.append(ziel_kenn)
    for nr, liste in hinten.items():
        absaetze[nr] = f"{absaetze[nr]} {' '.join(liste)}".strip()
    if nerv == "plexus_brachialis" and any(_TOS.match(t) for _n, _a, t in punkte):
        absaetze = [re.sub(r"\s*In Ruhe und bei Armabduktion [^\n]*?\(Thoracic outlet syndroms?\)\.", "", a) for a in absaetze]     # diktiert: kein „kein TOS“ daneben
    diag = {n for n, a, _t in punkte if a == "diagnose" and re.search(_DIAG_HW, _t, _K)}
    if diag:
        punkte = [x for x in punkte if x[1] != "befund" or not _BESCHREIB.search(x[2]) or _EIGENER_PUNKT.search(x[2])]
    andere = " ".join(t for _n, a, t in punkte if a != "op").lower()
    punkte = [x for x in punkte if x[1] != "op" or not _op_genannt(x[2], andere)]
    return "\n\n".join(a for a in absaetze if a.strip()), [t for _n, _a, t in punkte], [t for _n, _a, t in muskel], hinweise, ein


def _op_genannt(t, andere):
    w = re.findall(r"[a-zäöüß-]{4,}", re.sub(r"(?:status post|zustand nach|rechts|links|beidseits)", " ", t.lower()))
    return bool(w) and all(x in andere for x in w)


def _nur(s, nur_ergebnis):
    k = ns._satz_ende(s)
    if ns.regeln_0101():                        # „Ergebnis: Affektion … bei Status post Osteosynthese des Humerus“ ist nicht „Status post Osteosynthese des Humerus.“
        nur_ergebnis = [x for x in nur_ergebnis if abs(len(x.split()) - len(s.split())) <= 3]
    return any(k == ns._satz_ende(x) for x in nur_ergebnis)


def _nur_diagnose(p):
    """Der Satz ist nur eine Diagnose („Bild einer geringgradigen Axonotmesis …“) – ohne Beschreibung des Nervs."""
    return bool(_DIAG_SATZ.match(p) or _TOS.match(p)) and not _BESCHREIB.search(p) and not re.search(r"\bkein|\bnicht\b", p, _K)
