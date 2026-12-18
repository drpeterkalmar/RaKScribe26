import sys, types, pathlib
Z = {'kniepatr': 'kniegelenk_in_2_ebenen', 'uex1': 'ganzbeinaufnahme_im_stand', 'hws': 'halswirbelsäule_in_2_ebenen', 'lws': 'lendenwirbelsäule_in_2_ebenen'}
def bruecke(td):
    m = types.ModuleType('leistungen'); m.__file__ = str(pathlib.Path(td) / 'bruecke' / 'leistungen.py')
    m.KATALOG_LIVE, m.KATALOG_PAKET, m.ZUORDNUNG = '', 'k.tsv', 'z.tsv'
    m.katalog_laden = lambda k: None; m.zuordnung_lesen = lambda p: dict(Z)
    def aus(db, kat, zu):
        o = []
        for l in [x for x in db if x.get('untersuchung')]:
            t = str(l.get('text') or ''); s = 'rechts' if 'rechts' in t else 'links' if 'links' in t else None
            o.append({'kurz': l['kurz'], 'text': t, 'appc': '', 'modalitaet': l.get('modalitaet'), 'seite': s,
                      'vorlage': zu.get(l['kurz']), 'ohne_vorlage': False, 'bekannt': True, 'ziffer': l.get('ziffer'),
                      'accession': l.get('accession'), 'mammo': l.get('mammo')})
        return o
    m.aus_datenbank = aus; sys.modules['leistungen'] = m
