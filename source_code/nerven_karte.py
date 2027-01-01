"""Nervenkarte fürs Produkt: Satz → Station (= Absatz der Vorlage), abgeleitet aus tools/nerven/karte_quelle.py
(kaiscribe-nerven-anatomie-n1, Georg Riegler 31.12.2026). Je Station: Nummer, Name, Muster für Ort, Muskel und Aussage ohne Ort.
Station 0 wäre die Einleitung; beim Plexus cervicalis ist Absatz = Station − 1. Nicht von Hand ändern: tools/nerven/produkt_karte.py."""
from __future__ import annotations

import functools
import re

MUSKELSATZ = 'atroph|verschmächt|verfett|ödem|denervation|echogenit|echoreich|faszikulation|seitensymm|muskulatur (?:unauff|regel|normal|kräft)'

KARTE = {
    'medianus': [
        (1, 'Oberarm, Ellenbeuge, M. pronator teres',
         'axill|oberarm|humer|medianusgabel|antebrachii\\s+med|pronator(?!\\s+quadr)|lacertus|struthers|ellenbeug|ellbog|ellenbog|epi[ck]ondyl|inteross\\w*\\s+ant|bi[cz]eps',
         '',
         'scratch|knochenkontakt',
         'pronator\\s+quadratus\\s*-?sehne|septum|pronators\\b|\\b[pP]ronator-?(?:loge|kanal)',
         ''),
        (2, 'Unterarm',
         'unterarm(?!musk|flex|ext|aponeur|faszie)',
         '',
         '',
         '\\d\\s*(?:cm|mm)\\s+(?:proximal|oberhalb)\\s+(?:des|vom|der)\\s+(?:karpal|carpal|handgelenk|retina|lig)',
         ''),
        (3, 'Karpaltunnel bis Endäste',
         '\\bvlc\\b|metacarpophal|\\bmcp|karpal|carpal|carpi\\b|\\bcts\\b|thenarast|motorische\\w*\\s+ast|palmaris|hohlhand|endäste|digital|handgelenk|flexorensehn|flexorsehn|retina[ck]ul',
         '',
         'mm²|querschnitt|verdick|auftreib|eingeengt|einengung|kompress|motil|gleitf|tendovag|bursit|synov|narb|status post|zustand nach|release|gespalten|postoperativ|faszikul|neurom|persist|geteilt|bifid|lumbri\\w+\\s+(?:im|in den)',
         'r\\w*\\.?\\s+palmaris|unterarm\\s?-?(?:aponeuros|fas[zc]ie)|[kc]arpalkanal(?:ein|aus)gang|[kc]arpaltunnel(?:ein|aus)gang|operationsgebiet\\w*\\s+am\\s+distalen\\s+unterarm|thenarast|thenar[aä]?\\s?äst|motorische\\w*\\s+ast',
         '\\bcts\\b|release|bipart|bifid|mediana\\b|<\\s*12|nakamichi|operationsgebiet|postoperativ|radius'),
        (4, 'Muskeln',
         '',
         'thenar(?!\\s?[aä]st)|lum[bp]ri[ck]|handmusk|pronator\\s+quadratus|flexor\\s+(?:pol+icis|digitorum|carpi\\s+rad)|abductor\\s+pol+icis|opponens|unterarm(?:musk|flex)|handgelenksflex',
         '',
         '',
         ''),
    ],
    'ulnaris': [
        (1, 'Oberarm und Sulcus nervi ulnaris',
         'axill|oberarm|sulcus|kubital|cubital|septum|osborne|epi[ck]ondyl|tri[cz]eps|an[ck]on\\w+|ellbog|ellenbog|köpfen\\s+des|eintritt\\w*\\s+in\\s+den\\s+(?:m\\.|musculus)\\s+flexor|sul[ck]us|epitrochl',
         '',
         'mm²|querschnitt|verdick|auftreib|kompress|einengung|eingeengt|schnapp|luxat|luxier|vorverlager|status post|release|faszikul|epineur|narb',
         '',
         '<\\s*8|unter\\s+(?:8|9)|antebrachii\\s+med|(?<!teil)luxat|luxier|schnapp|humerus|ellenbogen'),
        (2, 'Unterarm und R. dorsalis',
         'unterarm(?!musk|flex|ext)|r\\w*\\.?\\s+dorsalis|styloideus|unterschied|distale\\w*\\s+ulna|extensor\\s+carpi\\s+uln|\\becu\\b',
         '',
         'neurom|äste\\b|\\bast\\b|teilt\\s+sich',
         '(?:\\d\\s*(?:cm|mm)|knapp)\\s+(?:proximal|oberhalb)\\s+(?:des|vom|der)\\s+(?:loge|guyon|handgelenk|pisi|carpus)',
         ''),
        (3, 'Loge de Guyon',
         'guyon|losregion|pisotri|pisif|(?:karpal|carpal)(?:tunnel|kanal)|handgelenk|metacarpophal|\\bmcp\\b|r\\w*\\.?\\s+(?:superfic|profund)|hamat|hohlhand|digital|kleinfinger',
         '',
         '',
         '',
         '<\\s*6'),
        (4, 'Muskeln',
         '',
         'thenar|lum[bp]ri[ck]|add?u[ck]tor\\s+pol+icis|interossei|interossär|handmusk|flexor\\s+carpi\\s+uln.*(?:atroph|seitens)|atroph.*flexor\\s+carpi\\s+uln|flexor\\s+digitorum|unterarmmusk|oberarmmusk',
         '',
         '',
         ''),
    ],
    'radialis': [
        (1, 'Oberarm und Sulcus nervi radialis',
         'axill|oberarm|humer|sulcus|cutaneus\\s+(?:brachii|antebr)|plattenosteo',
         '',
         'mm²|querschnitt|faszikul|verdick|auftreib|knochen',
         '\\d\\s*(?:cm|mm)\\s+(?:proximal|oberhalb)\\s+(?:des|vom|der)\\s+(?:ell|epi[ck])',
         ''),
        (2, 'Aufteilung in der Ellenbeuge',
         'aufteilung|teilt\\s+sich|bifurkation|ellenbeug|ellbog|ellenbog',
         '',
         '',
         '',
         ''),
        (3, 'R. profundus (N. interosseus posterior)',
         'profund|inteross\\w*\\s+post|frohse|supinator(?:log|tun|syn)|recurrens|durch\\w*\\s+(?:den\\s+)?m\\w*\\.?\\s+supinator|strecksehnenfach|verliert\\s+sich|leash',
         '',
         '',
         '(?:im|am|durch|in|distal|proximal|eintritt|verlauf)\\w*\\s+(?:de[nsm]\\s+)?(?:m\\.|musculus|muskel)\\s*supinator|supinator(?:aus|ein)',
         'pseudoneurom'),
        (4, 'R. superficialis',
         'superfic|wartenberg|radialseitig|tendovagin|dorsum',
         '',
         '',
         '',
         ''),
        (5, 'Muskeln',
         '',
         'tri[cz]eps|supinator|brachioradial|extens|unterarmmusk|abductor\\s+pollicis',
         '',
         '',
         ''),
    ],
    'ischiadicus': [
        (1, 'Foramen infrapiriforme, M. piriformis',
         'pirif|infrapir|glut|außenrotator|obturator|gemell',
         '',
         '',
         '',
         ''),
        (2, 'Ischiofemorale Distanz bis Aufteilung',
         'ischio-?\\s?femoral|quadratus\\s+fem|tendin|sehne|adhärenz|knieflex|oberschenkel(?!musk)|tuber|poplit|teilt\\s+sich',
         '',
         'verdick|auftreib|mm²|querschnitt|faszikul|narb|neurom|status post|hämatom|raumford|kontinu',
         '',
         ''),
        (3, 'Muskeln',
         '',
         'hamstring|bi[cz]eps\\s+fem|semi(?:tend|memb)|unterschenkel|muskulatur|gastrocn|tri[cz]eps\\s+surae|kompartment|\\btonus\\b',
         '',
         '',
         ''),
    ],
    'peroneus': [
        (1, 'Abgang bis Collum fibulae',
         'collum|caput\\s+fib|fibula(?:e|k|h)|peroneustunnel|poplit|surae\\s+lat|ischiad|knie|peroneus\\s+communis',
         '',
         'mm²|querschnitt|kompress|einengung|verdick|auftreib|faszikul|ganglion',
         '',
         '<\\s*13'),
        (2, 'R. superficialis',
         'superfic|distale\\w*\\s+fibula|cutaneus\\s+(?:dorsalis|medial|intermed)|durchtritt|faszie|subfas[cz]ial|fasziotom|r\\w*\\.?\\s+(?:medialis|intermed)',
         '',
         'narb|neurom',
         'r\\w*\\.?\\s+(?:cutaneus\\s+)?(?:dorsalis\\s+)?(?:medialis|intermed)',
         ''),
        (3, 'R. profundus',
         'profund|sprunggelenk|\\bosg\\b|tarsaltun|fußrück|metatars|navicul',
         '',
         '',
         'extensor\\s+hal+ucis\\s+brev',
         ''),
        (4, 'Muskeln',
         '',
         'peron\\w*-?\\s?(?:und|musk|long|brev)|tibialis\\s+ant|unterschenkelmusk|extensor|muskulatur|kompartment|muskelgrupp|muskeläst',
         '',
         '',
         ''),
    ],
    'tibialis': [
        (1, 'Fossa poplitea',
         'poplit|surae\\s+med|kniekehl|baker|bifurkation(?!\\s+in)|kniegelenk',
         '',
         '',
         '',
         '<\\s*24'),
        (2, 'Unterschenkel',
         'unterschenkel(?!musk)|soleus-?\\s?(?:arkade|bogen|access)|wade(?!nmusk)|frakturspalt',
         '',
         '',
         '',
         ''),
        (3, 'Posteriorer Tarsaltunnel',
         'tarsaltun|calcane|kalkane|zusatzmusk|muskelbauch|malleol|ferse|flexor\\s+hal+ucis\\s+longus|tendovagin|dorsalext|musculus\\s+flexor\\s+hal+ucis(?!\\s+brev)',
         '',
         'mm²|querschnitt|eingeengt|einengung|ganglion|kompress|varize',
         'posteriore\\w*\\s+tarsal',
         '<\\s*14|flüssigkeitsmark'),
        (4, 'Sustentaculum tali (Schnappen)',
         'sustentac|tuberculum\\s+med',
         '',
         'schnapp|flexions-\\s+und\\s+extens',
         'sustentac|tuberculum\\s+med',
         ''),
        (5, 'Rr. plantares, Knot of Henry, Morton',
         'plantar|henry|morton|metatars|metacarp|interdig|zehe|digital|baxter|\\bmtp|strahl',
         '',
         'neurom|messend',
         'knot\\s+of',
         ''),
        (6, 'Muskeln',
         '',
         'gastrocn|soleus|tri[cz]eps\\s+surae|flexor\\s+(?:digitorum|hallucis)\\s+brev|abductor|quadratus\\s+plant|fu(?:ß|ss)musk|unterschenkelmusk|muskulatur|kompartment',
         '',
         '',
         ''),
    ],
    'femoralis': [
        (1, 'Leistenband (Kaliber)',
         'leistenb|inguinal|supralig',
         '',
         'mm²|querschnitt|verdick|auftreib|faszikul|narb|hämatom',
         '',
         ''),
        (2, 'Kontinuität und Aufteilung',
         'kontinuit|teilt\\s+sich|endäste|infralig|nervenäste|saphen|cutan',
         '',
         'neurom|dehiszenz',
         '',
         ''),
        (3, 'Muskeln',
         '',
         'psoas|ilia[ck]us|quadri[cz]|vastus|rectus|oberschenkelmusk|sartorius|muskulatur',
         '',
         '',
         ''),
    ],
    'cfl': [
        (1, 'Verlauf an der ASIS bis zu den Endästen',
         '.',
         '',
         '.',
         '',
         ''),
    ],
    'plexus_brachialis': [
        (1, 'Supraclaviculär (Wurzeln, Trunci)',
         'supra\\w*vi[ck]ul(?!\\w*ar[ei]s)|wurzel|\\bc\\s?[5-8]\\b|\\bth\\s?1\\b|trunc|s[ck]alen|halsripp|stummel|[ck]osto-?korp|tuberculum\\s+post|interskal|suprascap|supraspin|\\bc7\\b',
         '',
         'mm²|echogenit|querschnitt',
         's[ck]al[ae]*n?ektom|resektion\\s+der\\s+1|1\\.\\s*rippe',
         's[ck]ala?en'),
        (2, 'Infraclaviculär (Faszikuli, costoclaviculärer Raum, Axilla)',
         'infra\\w*vi[ck]ul|fas[cz]i[ck]ul(?:us|i)\\b|[ck]osto-?[ck]la|subclavi|axill|pe[ck]toral|langer|abdu[ck]tion|\\btos\\b|thorac|serrat|medianusgabel|armelev|oberarm|musculocut|fas[cz]iuli',
         '',
         'narb|stenose|thromb|\\bplexus\\b',
         'medianusgabel|fas[cz]i[ck]ul(?:us|i)\\s+(?:med|lat|post|ant)|axill',
         ''),
        (3, 'Schluss: Nn. supraclaviculares (NB), Kennmuskulatur',
         'nerv\\w*\\s+supra\\w*vi[ck]ul\\w*ares|kennmusk',
         'delto|bi[cz]eps|brachioradial|tri[cz]eps|thenar|kennmusk|extens|lumbri|infraspin|armmusk',
         'neurom|faszikulation',
         '',
         ''),
    ],
    'plexus_cervicalis': [
        (1, 'Mm. scaleni, M. sternocleidomastoideus, Punctum nervosum',
         's[ck]alen|sternocl|punctum',
         '',
         '',
         '',
         ''),
        (2, 'Obere HWS',
         'facett|hws|osteoph',
         '',
         '',
         '',
         ''),
        (3, 'Aszendierende Äste C2–C3',
         'aszend|auricul|occipit|transvers|c2',
         '',
         '',
         '',
         ''),
        (4, 'Deszendierende Äste C3–C4',
         'deszend|supra\\w*vi[ck]ul',
         '',
         '',
         '',
         ''),
        (5, 'N. phrenicus',
         'phreni|zwerchf',
         '',
         '',
         '',
         ''),
        (6, 'Hoffmann-Tinel',
         'tinel|hoffmann',
         '',
         '',
         '',
         ''),
    ],
    'pudendus': [
        (1, 'Gluteal: Lig. sacrospinale/sacrotuberale, M. obturator internus',
         '.',
         '',
         '.',
         '',
         ''),
    ],
    'iliohypogastricus': [
        (1, 'Inguinalregion, Leistenkanal',
         'inguinal(?!is)|leiste|genitalis|hernie|pressversuch|kremaster|leistenkanal',
         '',
         'narb',
         '',
         ''),
        (2, 'Seitliche Bauchmuskulatur',
         'entlang\\s+des\\s+nervus\\s+ilio|seitlich|ilio(?:hypo|ing)|genitofem',
         'bauchmusk|obliqu|transversus',
         'neurom',
         '',
         ''),
    ],
}

ANTWORTEN = {
    'saphenus': [
        (1, 'Adduktorenkanal (M. sartorius, M. vastus medialis)',
         'addu[ck]tor|sartor|vastus|oberschenkel|femoral|hunter',
         '',
         'mm²|querschnitt|verdick|auftreib|faszikul',
         '',
         ''),
        (2, 'R. infrapatellaris am medialen Knie',
         '\\bknie|patell|tibiakopf|\\bpes\\b|arthroskop',
         '',
         'neurom|narb',
         'infrapatell',
         ''),
        (3, 'Unterschenkel entlang der V. saphena magna bis Innenknöchel',
         'unterschenkel|saphena|malleol|knöchel|wade|fu(?:ß|ss)|endäst',
         '',
         '',
         '',
         ''),
    ],
    'frei': [
        (1, 'freier Absatz mit dem Diktat',
         '.',
         '',
         '.',
         '',
         ''),
    ],
}


@functools.lru_cache(None)
def _karte_lesen(nerv, antworten):
    r = lambda p: re.compile("(?i)" + p) if p else None   # noqa: E731
    return [(nr, name) + tuple(r(x) for x in m) for nr, name, *m in antworten and ANTWORTEN.get(nerv) or KARTE[nerv]]


def _karte(nerv):
    import nervensono as ns   # noqa: PLC0415
    return _karte_lesen(nerv, ns.antworten())


def gibt(nerv):
    """Nerv steht nur in der Karte nach Georgs Antworten (Vorlage N. saphenus, freier Absatz)."""
    return nerv in ANTWORTEN


_MUSKELAUSSAGE = re.compile("(?i)" + MUSKELSATZ + r"|umbau|kompartment|muskelb[aä]uch|muskelgrupp|ansteuer|ansprech")


def ist_muskelsatz(satz, nerv):
    """Atrophie, Verfettung, Ödem … eines Kennmuskels dieses Nervs → Nummer des Muskelabsatzes, sonst 0."""
    for nr, _n, _o, mu, *_x in _karte(nerv):
        if mu and re.search("(?i)" + MUSKELSATZ, satz) and (mu.search(satz) or re.search("(?i)kennmusk", satz)):
            return nr
    return 0


def muskelabsatz(nerv):
    return next((k[0] for k in reversed(_karte(nerv)) if k[3]), 0)


def muskelaussage(satz):
    """„Kein fettiger Umbau.“, „Keine Atrophiezeichen.“: Aussage über Muskeln ohne Muskelnamen (gilt nur nach einem Muskelsatz)."""
    return bool(_MUSKELAUSSAGE.search(satz))


def station(satz, nerv, davor=None):
    """→ (Station, Grund). davor = Station der vorigen Aussage desselben Nervs (nie der Muskelabsatz als Notlösung)."""
    k = _karte(nerv)
    for n, _n, _o, _m, _x, vor, _f in k:
        if vor and vor.search(satz):
            return n, "ort"
    nr = ist_muskelsatz(satz, nerv)
    if nr:
        return nr, "muskel"
    orte = [(m.start(), n) for n, _n, o, *_x in k if o for m in [o.search(satz)] if m]
    if orte:
        return min(orte)[1], "ort"
    for n, _n, _o, mu, *_x in k:
        if mu and mu.search(satz):
            return n, "muskel"
    for n, _n, _o, _m, _x, _v, fest in k:
        if fest and fest.search(satz):
            return n, "fest"
    if davor is not None:
        return davor, "davor"
    for n, _n, _o, _m, x, *_v in k:
        if x and x.search(satz):
            return n, "aussage"
    return k[0][0], "vorgabe"
