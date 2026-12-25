"""Voice the narration script (data/narration.csv) into audio/en/<id>.mp3 and audio/sr/<id>.mp3, with macOS
voices: Ava (Premium) for English, Lana (Croatian, the only South Slavic voice on macOS) for Serbian. Writes each
clip's length to data/narration_dur.csv for tools/build.py. Needs macOS `say` and `lame`.

Spoken text only: SAY_FIX respells names the voices get wrong; the script itself stays as written.

    python3 tools/narrate.py            # every clip
    python3 tools/narrate.py b2026 dead # only these steps
"""
import csv, os, subprocess, sys, tempfile, wave

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VOICE = {'en': 'Ava (Premium)', 'sr': 'Lana'}
RATE = {'en': 175, 'sr': 170}   # words a minute: a little slower than the voices' default, for a map to be watched
SAY_FIX = {
    'en': [('Barič', 'Bahritch'), ('Krušik', 'Krooshik'), ('Prva Iskra', 'Perva Iskra'), ('GRU', 'G R U'), ('BIRN', 'Burn'),
           ('OCCRP', 'O C C R P'), ('T3', 'T three'), ('3:14', '3 14'), ('3:38', '3 38'), ('TNT', 'T N T')],
    'sr': [('T3', 'Te tri'), ('TNT', 'Te-En-Te'), ('GRU', 'Ge-Er-U'), ('BIRN-a', 'Birna'), ('OCCRP-a', 'O-Ce-Ce-Er-Pe-a'), ('NATO', 'Nato')],
}


def spoken(lang, text):
    for a, b in SAY_FIX[lang]:
        text = text.replace(a, b)
    return text


def main(only):
    rows = list(csv.DictReader(open(os.path.join(ROOT, 'data', 'narration.csv'), newline='', encoding='utf-8')))
    durf = os.path.join(ROOT, 'data', 'narration_dur.csv')
    dur = {}
    if os.path.exists(durf):
        for r in csv.DictReader(open(durf, newline='')):
            dur[(r['id'], r['lang'])] = r['s']
    with tempfile.TemporaryDirectory() as tmp:
        for r in rows:
            if only and r['id'] not in only:
                continue
            for lang in ('en', 'sr'):
                os.makedirs(os.path.join(ROOT, 'audio', lang), exist_ok=True)
                wav, mp3 = os.path.join(tmp, 'x.wav'), os.path.join(ROOT, 'audio', lang, r['id'] + '.mp3')
                subprocess.run(['say', '-v', VOICE[lang], '-r', str(RATE[lang]), '--data-format=LEI16@24000', '-o', wav, spoken(lang, r[lang])], check=True)
                with wave.open(wav) as w:
                    dur[(r['id'], lang)] = '%.2f' % (w.getnframes() / w.getframerate())
                subprocess.run(['lame', '--quiet', '-m', 'm', '-b', '48', wav, mp3], check=True)
                print(r['id'], lang, dur[(r['id'], lang)])
    with open(durf, 'w', newline='') as f:
        wr = csv.writer(f)
        wr.writerow(['id', 'lang', 's'])
        for (i, lang), s in sorted(dur.items()):
            wr.writerow([i, lang, s])


if __name__ == '__main__':
    main(set(sys.argv[1:]))
