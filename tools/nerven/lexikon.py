"""Begriffe, nach denen die Nervenbefunde ausgezählt werden (nur Fachwörter, keine Patientendaten)."""
import re
ORT = {
    "Axilla": r"axill", "Oberarm": r"oberarm|humerus(?!kopf)", "Sulcus nervi ulnaris": r"sulcus(?!\s+(?:n\w*\.?\s+radial|bicip|inter))|kubital|cubital",
    "Sulcus nervi radialis": r"sulcus\s+n\w*\.?\s+radial", "Epicondylus": r"epi[ck]ondyl", "Septum intermusculare": r"septum",
    "Osborne-Ligament/Faszie": r"osborne|retinakulum|retinaculum(?!\s+(?:musc|flex|m\.))", "Ellenbeuge/Ellbogen": r"ellenbeug|ellbog|ellenbog|cubit",
    "Pronator teres": r"pronator(?!\s+quadr)|lacertus", "N. interosseus anterior": r"inteross\w*\s+ant", "Unterarm": r"unterarm", "Karpaltunnel": r"karpal|carpal|lig\w*\.?\s+carpi|\bcts\b",
    "Thenarast": r"thenarast|motorische\w*\s+(?:thenar|ast)", "Ramus palmaris": r"r\w*\.?\s+palmaris", "Loge de Guyon": r"guyon",
    "Ramus dorsalis": r"r\w*\.?\s+dorsalis", "Ramus profundus": r"r\w*\.?\s+profund|inteross\w*\s+post", "Ramus superficialis": r"r\w*\.?\s+superfic",
    "Frohse/Supinatorloge": r"frohse|supinatorlog|supinatortunnel", "A. radialis recurrens": r"recurrens", "Strecksehnenfach": r"strecksehn",
    "Hohlhand/Finger": r"hohlhand|finger|digital", "Foramen infrapiriforme": r"infrapirif", "Piriformis": r"\bm\w*\.?\s+pirif|piriformis",
    "ischiofemorale Distanz": r"ischio-?\s?femoral", "Hamstring-Ansatz": r"hamstring", "Oberschenkel": r"oberschenkel", "Glutealregion": r"glut",
    "Fossa poplitea": r"poplit", "Collum/Caput fibulae": r"collum|fibulak|caput\s+fib|fibula", "Unterschenkel": r"unterschenkel",
    "Sprunggelenk": r"sprunggelenk|\bosg\b", "Tarsaltunnel": r"tarsaltun", "Sustentaculum/Malleolus": r"sustentac|malleol",
    "Rr. calcanei": r"calcane|kalkane", "Rr. plantares": r"plantar", "Knot of Henry": r"henry", "Intermetatarsal/Morton": r"morton|metatars|interdig",
    "Leistenband/Leiste": r"leistenb|inguinal|infraligament|supraligament|leiste", "ASIS": r"asis|spina\s+iliaca\s+anterior",
    "supraclaviculär": r"supra\w*vicul|interskalen|scalen|skalen", "infraclaviculär": r"infra\w*vicul", "costoclaviculär": r"[ck]osto-?[ck]lav",
    "Halsrippe/Band": r"halsripp|stummelr|costokorp|kostokorp|tuberculum\s+post", "Pectoralis minor": r"pectoralis|pektoral",
}
MUSKEL = {
    "Thenar": r"thenarmusk|thenar(?!ast)|abductor\s+pollicis|opponens", "Lumbrikal": r"lumbri[ck]", "Hypothenar": r"hypothenar", "Interossei/Adductor pollicis": r"interossei|interossär\w*\s*musk|interosseusmusk|add?uctor\s+pollicis",
    "Pronator quadratus": r"pronator\s+quadratus", "Unterarmflexoren": r"flexor\s+(?:carpi|digitorum\s+prof|pollicis)|flexorenmusk", "Extensoren Unterarm": r"extensor\s+(?:carpi|digitorum\s+com|digitorum$|indicis|pollicis)|handgelenksextens|extensorenmusk",
    "Trizeps": r"tri[cz]eps", "Supinator": r"\bm\w*\.?\s+supinator|supinator(?!log)", "Brachioradialis": r"brachioradial", "Bizeps/Brachialis": r"bi[cz]eps(?!sehne)|\bm\.\s+brachialis",
    "Deltoideus": r"delto", "Supra-/Infraspinatus": r"(?:supra|infra)spinat", "Serratus/Trapezius": r"serrat|trapez", "Quadratus femoris": r"quadratus\s+fem", "Peronealmuskulatur": r"peronealmusk|peroneal-|peron\w+\s+(?:longus|brevis)",
    "Tibialis anterior/anteriore Muskulatur": r"tibialis\s+anterior|anteriore\s+unterschenkelm|extensor\s+digitorum\s+(?:brevis|longus)|extensor\s+hallucis", "dorsale Unterschenkelmuskulatur": r"dorsale\s+unterschenkelm|gastrocn|soleus|tri[cz]eps\s+surae",
    "kleine Fußmuskeln": r"kleine\w*\s+fu(?:ß|ss)|flexor\s+digitorum\s+brevis|abductor\s+hallucis|abductor\s+digiti", "Quadrizeps/anteriore Oberschenkelmuskulatur": r"quadri[cz]|vastus|rectus\s+femoris|anteriore\s+oberschenkelm", "Hamstring-Muskulatur": r"hamstring-?\s?musk",
    "Bauchmuskulatur": r"bauchmusk|obliquus|transversus", "Obturator internus": r"obturator", "Anconeus epitrochlearis": r"an[ck]on\w*\s+epi", "Subclavius": r"subclavi[cu]",
}
AUSSAGE = {
    "Querschnittsfläche (mm²)": r"mm²|mm2|querschnittsfl|\bcsa\b", "Verdickung/Auftreibung": r"verdick|auftreib|aufgetrieb", "Einengung/Kompression": r"eingeengt|einengung|kompress|komprim",
    "Faszikuläre Struktur": r"faszikul(?!at)", "Motilität": r"motil|gleitf|verschieblich", "Schnappen/Luxation": r"schnapp|luxat|luxier", "Atrophie": r"atroph|verschmächt", "Echogenität/Ödem/Verfettung": r"echogenit|ödem|verfett",
    "Tendovaginitis/Bursitis": r"tendov|bursit|tenosyn", "Status post OP": r"status\s+post|zustand\s+nach|\bz\.\s?n\.|postoperativ|gespalten|release", "Narbe": r"narb|fibros", "Neurom/Kontinuität": r"neurom|dehiszenz|kontinuität|durchtrenn|ruptur",
    "Raumforderung/Ganglion": r"ganglion|raumford|lipom|tumor|schwannom", "Variante": r"variante|geteilt|akzessor|persist|bifid", "Tinel/Scratch-Collapse": r"tinel|scratch", "Axonotmesis/Neuropraxie": r"axonot|neurap|neuropra|neurot",
    "Syndrom": r"syndrom|\bcts\b|meralgia", "Knochenkontakt": r"knochen", "Gefäß/Thrombose": r"arteri|ven[ae]\b|thromb",
}
ALLE = {(g, k): re.compile("(?i)" + p) for g, d in (("Ort", ORT), ("Muskel", MUSKEL), ("Aussage", AUSSAGE)) for k, p in d.items()}


def begriffe(s):
    return [k for k, r in ALLE.items() if r.search(s)]
