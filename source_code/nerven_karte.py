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
         'axill|oberarm|humer|pronator(?!\\s+quadr)|lacertus|struthers|ellenbeug|ellbog|ellenbog|epi[ck]ondyl|inteross\\w*\\s+ant|bi[cz]eps',
         '',
         'scratch|knochenkontakt'),
        (2, 'Unterarm',
         'unterarm(?!musk)',
         '',
         ''),
        (3, 'Karpaltunnel bis Endäste',
         'karpal|carpal|carpi\\b|\\bcts\\b|thenarast|motorische\\w*\\s+ast|palmaris|hohlhand|endäste|digital|handgelenk|flexorensehn|flexorsehn|retina[ck]ul',
         '',
         'mm²|querschnitt|verdick|auftreib|eingeengt|einengung|kompress|motil|gleitf|tendovag|bursit|synov|narb|status post|zustand nach|release|gespalten|postoperativ|faszikul|neurom|persist|geteilt|bifid|lumbri\\w+\\s+(?:im|in den)'),
        (4, 'Muskeln',
         '',
         'thenar(?!ast)|lumbri[ck]|handmusk|pronator\\s+quadratus|flexor\\s+(?:pollicis|digitorum)|abductor\\s+pollicis|opponens|unterarmmusk',
         ''),
    ],
    'ulnaris': [
        (1, 'Oberarm und Sulcus nervi ulnaris',
         'axill|oberarm|sulcus|kubital|cubital|septum|osborne|epi[ck]ondyl|tri[cz]eps|an[ck]on\\w+|ellbog|ellenbog|retina[ck]ul|köpfen\\s+des',
         '',
         'mm²|querschnitt|verdick|auftreib|kompress|einengung|eingeengt|schnapp|luxat|luxier|vorverlager|status post|release|faszikul|epineur|narb'),
        (2, 'Unterarm und R. dorsalis',
         'unterarm(?!musk)|r\\w*\\.?\\s+dorsalis|pisiforme',
         '',
         'neurom'),
        (3, 'Loge de Guyon',
         'guyon|losregion|r\\w*\\.?\\s+(?:superfic|profund)|hamat|hohlhand|digital|kleinfinger',
         '',
         ''),
        (4, 'Muskeln',
         '',
         'thenar|lumbri[ck]|add?u[ck]tor\\s+pollicis|interossei|interossär|handmusk|flexor\\s+carpi\\s+uln.*(?:atroph|seitens)|flexor\\s+digitorum|unterarmmusk',
         ''),
    ],
    'radialis': [
        (1, 'Oberarm und Sulcus nervi radialis',
         'axill|oberarm|humer|sulcus|cutaneus\\s+(?:brachii|antebr)|plattenosteo',
         '',
         'mm²|querschnitt|faszikul|verdick|auftreib|knochen'),
        (2, 'Aufteilung in der Ellenbeuge',
         'aufteilung|teilt\\s+sich',
         '',
         ''),
        (3, 'R. profundus (N. interosseus posterior)',
         'profund|inteross\\w*\\s+post|frohse|supinator(?:log|tun|syn)|recurrens|durch\\w*\\s+(?:den\\s+)?m\\w*\\.?\\s+supinator|strecksehnenfach|verliert\\s+sich|leash',
         '',
         ''),
        (4, 'R. superficialis',
         'superfic|wartenberg|radialseitig|tendovagin|dorsum',
         '',
         ''),
        (5, 'Muskeln',
         '',
         'tri[cz]eps|supinator|brachioradial|extens|unterarmmusk|abductor\\s+pollicis',
         ''),
    ],
    'ischiadicus': [
        (1, 'Foramen infrapiriforme, M. piriformis',
         'pirif|glut|außenrotator|obturator|gemell',
         '',
         ''),
        (2, 'Ischiofemorale Distanz bis Aufteilung',
         'ischio-?\\s?femoral|quadratus\\s+fem|tendin|sehne|oberschenkel(?!musk)|tuber|poplit|teilt\\s+sich',
         '',
         'verdick|auftreib|mm²|querschnitt|faszikul|narb|neurom|status post|hämatom|raumford|kontinu'),
        (3, 'Muskeln',
         '',
         'hamstring|bi[cz]eps\\s+fem|semi(?:tend|memb)|unterschenkel|muskulatur|gastrocn',
         ''),
    ],
    'peroneus': [
        (1, 'Abgang bis Collum fibulae',
         'collum|caput\\s+fib|fibula(?:e|k)|poplit|surae\\s+lat|ischiad|knie|peroneus\\s+communis',
         '',
         'mm²|querschnitt|kompress|einengung|verdick|auftreib|faszikul|ganglion'),
        (2, 'R. superficialis',
         'superfic|distale\\w*\\s+fibula|cutaneus\\s+dorsalis|durchtritt|faszie',
         '',
         'narb|neurom'),
        (3, 'R. profundus',
         'profund|sprunggelenk|\\bosg\\b|tarsaltun|fußrück|metatars',
         '',
         ''),
        (4, 'Muskeln',
         '',
         'peron\\w*-?\\s?(?:und|musk|long|brev)|tibialis\\s+ant|unterschenkelmusk|extensor|muskulatur',
         ''),
    ],
    'tibialis': [
        (1, 'Fossa poplitea',
         'poplit|surae\\s+med|kniekehl|baker',
         '',
         ''),
        (2, 'Unterschenkel',
         'unterschenkel(?!musk)|soleus-?(?:arkade|bogen)|wade',
         '',
         ''),
        (3, 'Posteriorer Tarsaltunnel',
         'tarsaltun|calcane|kalkane|zusatzmusk|muskelbauch|malleol|ferse',
         '',
         'mm²|querschnitt|eingeengt|einengung|ganglion|kompress|varize'),
        (4, 'Sustentaculum tali (Schnappen)',
         'sustentac|tuberculum\\s+med',
         '',
         'schnapp|flexions-\\s+und\\s+extens'),
        (5, 'Rr. plantares, Knot of Henry, Morton',
         'plantar|henry|morton|metatars|interdig|zehe|digital',
         '',
         'neurom|messend'),
        (6, 'Muskeln',
         '',
         'gastrocn|soleus|tri[cz]eps\\s+surae|flexor\\s+(?:digitorum|hallucis)\\s+brev|abductor|quadratus\\s+plant|fu(?:ß|ss)musk|unterschenkelmusk|muskulatur',
         ''),
    ],
    'femoralis': [
        (1, 'Leistenband (Kaliber)',
         'leistenb|inguinal|psoas|ilia[ck]us|supralig',
         '',
         'mm²|querschnitt|verdick|auftreib|faszikul|narb|hämatom'),
        (2, 'Kontinuität und Aufteilung',
         'kontinuit|teilt\\s+sich|endäste|infralig',
         '',
         'neurom|dehiszenz'),
        (3, 'Muskeln',
         '',
         'quadri[cz]|vastus|rectus|oberschenkelmusk|sartorius|muskulatur',
         ''),
    ],
    'cfl': [
        (1, 'Verlauf an der ASIS bis zu den Endästen',
         '.',
         '',
         '.'),
    ],
    'plexus_brachialis': [
        (1, 'Supraclaviculär (Wurzeln, Trunci)',
         'supra\\w*vi[ck]ul|wurzel|\\bc\\s?[5-8]\\b|\\bth\\s?1\\b|trunc|s[ck]alen|halsripp|stummel|[ck]osto-?korp|tuberculum\\s+post|interskal|suprascap|supraspin|\\bc7\\b',
         '',
         'mm²|echogenit|querschnitt'),
        (2, 'Infraclaviculär (Faszikuli, costoclaviculärer Raum, Axilla)',
         'infra\\w*vi[ck]ul|fas[cz]i[ck]ul(?:us|i)\\b|[ck]osto-?[ck]la|subclavi|axill|pe[ck]toral|langer|abdu[ck]tion|\\btos\\b|thorac|serrat',
         '',
         'narb|stenose|thromb'),
        (3, 'Schluss: Nn. supraclaviculares (NB), Kennmuskulatur',
         'nerv\\w*\\s+supra\\w*vi[ck]ul\\w*ares|kennmusk',
         'delto|bi[cz]eps|brachioradial|tri[cz]eps|thenar|kennmusk|extens|lumbri|infraspin|armmusk',
         'neurom|faszikulation'),
    ],
    'plexus_cervicalis': [
        (1, 'Mm. scaleni, M. sternocleidomastoideus, Punctum nervosum',
         's[ck]alen|sternocl|punctum',
         '',
         ''),
        (2, 'Obere HWS',
         'facett|hws|osteoph',
         '',
         ''),
        (3, 'Aszendierende Äste C2–C3',
         'aszend|auricul|occipit|transvers|c2',
         '',
         ''),
        (4, 'Deszendierende Äste C3–C4',
         'deszend|supra\\w*vi[ck]ul',
         '',
         ''),
        (5, 'N. phrenicus',
         'phreni|zwerchf',
         '',
         ''),
        (6, 'Hoffmann-Tinel',
         'tinel|hoffmann',
         '',
         ''),
    ],
    'pudendus': [
        (1, 'Gluteal: Lig. sacrospinale/sacrotuberale, M. obturator internus',
         '.',
         '',
         '.'),
    ],
    'iliohypogastricus': [
        (1, 'Inguinalregion, Leistenkanal',
         'inguinal(?!is)|leiste|genitofem|hernie|pressversuch|kremaster',
         '',
         'narb'),
        (2, 'Seitliche Bauchmuskulatur',
         'entlang\\s+des\\s+nervus\\s+ilio|seitlich',
         'bauchmusk|obliqu|transversus',
         'neurom'),
    ],
}


@functools.lru_cache(None)
def _karte(nerv):
    r = lambda p: re.compile("(?i)" + p) if p else None   # noqa: E731
    return [(nr, name, r(o), r(m), r(x)) for nr, name, o, m, x in KARTE[nerv]]


def ist_muskelsatz(satz, nerv):
    """Atrophie, Verfettung, Ödem … eines Kennmuskels dieses Nervs → Nummer des Muskelabsatzes, sonst 0."""
    for nr, _n, _o, mu, _x in _karte(nerv):
        if mu and re.search("(?i)" + MUSKELSATZ, satz) and (mu.search(satz) or re.search("(?i)kennmusk", satz)):
            return nr
    return 0


def station(satz, nerv, davor=None):
    """→ (Station, Grund). davor = Station der vorigen Aussage desselben Nervs (nie der Muskelabsatz als Notlösung)."""
    k = _karte(nerv)
    nr = ist_muskelsatz(satz, nerv)
    if nr:
        return nr, "muskel"
    orte = [(m.start(), n) for n, _n, o, _m, _x in k if o for m in [o.search(satz)] if m]
    if orte:
        return min(orte)[1], "ort"
    for n, _n, _o, mu, _x in k:
        if mu and mu.search(satz):
            return n, "muskel"
    if davor is not None:
        return davor, "davor"
    for n, _n, _o, _m, x in k:
        if x and x.search(satz):
            return n, "aussage"
    return k[0][0], "vorgabe"
