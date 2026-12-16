import asyncio, json, os, edge_tts
os.makedirs('tts/out', exist_ok=True)
text = open('tts/metin.txt', encoding='utf-8').read().strip()
VARS = {'ahmet_hizli': ('tr-TR-AhmetNeural', '+14%', '+4Hz'),
        'ahmet_normal': ('tr-TR-AhmetNeural', '+6%', '+2Hz'),
        'emel_hizli': ('tr-TR-EmelNeural', '+12%', '+2Hz')}
async def one(name, v, rate, pitch):
    c = edge_tts.Communicate(text, v, rate=rate, pitch=pitch, boundary='WordBoundary')
    words = []
    with open(f'tts/out/{name}.mp3', 'wb') as f:
        async for ch in c.stream():
            if ch['type'] == 'audio':
                f.write(ch['data'])
            elif ch['type'] == 'WordBoundary':
                words.append([ch['offset'] / 1e7, ch['duration'] / 1e7, ch['text']])
    json.dump(words, open(f'tts/out/{name}.json', 'w', encoding='utf-8'), ensure_ascii=False)
    print(name, len(words), 'kelime')
async def main():
    for n, a in VARS.items():
        await one(n, *a)
asyncio.run(main())
