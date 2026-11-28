import asyncio
import hashlib
import json
import sys
from pathlib import Path

import edge_tts
from pydub import AudioSegment

ROOT = Path(__file__).resolve().parent
CACHE = ROOT / 'cache'
CACHE.mkdir(exist_ok=True)
VOICES = {
    "fr": "fr-FR-DeniseNeural",
    "el": "el-GR-NestorasNeural"
}
DURATION = 10 * 60 * 1000
PAUSE = 4000
REPETITIONS = 2

async def speak(text, lang):
    voice = VOICES[lang]
    rate = '-25%' if lang == 'el' else '+0%'

    key = hashlib.sha256(
        f'{voice}|{rate}|{text}'.encode()
    ).hexdigest()

    path = CACHE / f'{key}.mp3'

    # Réutilisation du cache
    if path.exists() and path.stat().st_size > 0:
        return AudioSegment.from_mp3(path)

    tmp = path.with_suffix('.tmp')

    # Maximum de 5 tentatives
    for attempt in range(1, 6):
        try:
            print(f"Génération audio : {text}")

            await edge_tts.Communicate(
                text,
                voice,
                rate=rate
            ).save(str(tmp))

            if not tmp.exists() or tmp.stat().st_size == 0:
                raise RuntimeError("Fichier audio vide")

            audio = AudioSegment.from_mp3(tmp)
            tmp.replace(path)

            await asyncio.sleep(0.5)

            return audio

        except Exception as error:
            tmp.unlink(missing_ok=True)

            print(f"Erreur ({attempt}/5) : {error}")

            if attempt == 5:
                raise

            delay = attempt * 2

            print(f"Nouvelle tentative dans {delay}s...")
            await asyncio.sleep(delay)

async def main():
    words = json.loads((ROOT / 'data' / 'fr-el' / 'vocabulaire.json').read_text(encoding='utf-8'))
    if not words:
        raise ValueError('Le vocabulaire est vide.')
    silence = AudioSegment.silent
    intro = await speak('Bienvenue. Écoutez et répétez les mots grecs.', 'fr')
    outro = await speak('Session terminée. Bravo !', 'fr')
    session = intro + silence(1000)
    blocks = []
    for word in words:
        print(f"Préparation : {word['fr']} — {word['el']}")
        fr = await speak(word['fr'], 'fr')
        el = await speak(word['el'], 'el')
        discovery = fr + silence(700)
        for _ in range(REPETITIONS):
            discovery += el + silence(PAUSE)
        review = fr + silence(PAUSE) + el + silence(PAUSE)
        blocks.append((discovery, review))
    review_intro = await speak('À vous de retrouver la traduction grecque.', 'fr') + silence(1000)
    for discovery, _ in blocks:
        if len(session) + len(discovery) + len(outro) > DURATION:
            break
        session += discovery
    if len(session) + len(review_intro) + len(blocks[0][1]) + len(outro) <= DURATION:
        session += review_intro
        i = 0
        while True:
            review = blocks[i % len(blocks)][1]
            if len(session) + len(review) + len(outro) > DURATION:
                break
            session += review
            i += 1
    session += outro
    output = ROOT / 'session_grec.mp3'
    session.export(output, format='mp3', bitrate='96k')
    print(f'{output} — {len(session)/1000:.1f} secondes')

if __name__ == '__main__':
    # Le vocabulaire grec doit aussi pouvoir être affiché dans les sorties redirigées.
    sys.stdout.reconfigure(encoding='utf-8')
    asyncio.run(main())
