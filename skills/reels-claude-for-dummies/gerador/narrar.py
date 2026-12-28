# Narra cada fala (voz Antonio) e guarda o tempo de cada palavra em tempos.json.
# Uso, dentro da pasta do lote: uvx --with edge-tts python <skill>/gerador/narrar.py [+10%]
# pronuncia.json: uma palavra pode virar várias; expressão de várias palavras mantém a quantidade.
import asyncio, json, os, re, sys
import edge_tts
AQUI = os.path.dirname(os.path.realpath(__file__))
VOZ, RITMO = 'pt-BR-AntonioNeural', (sys.argv[1] if len(sys.argv) > 1 else '+10%')
F = json.load(open('falas.json')); PRON = json.load(open(f'{AQUI}/pronuncia.json'))
limpa = lambda s: re.sub(r'[^\w]', '', s).lower()

def falado(toks):
    """Para cada palavra da tela, o que a voz diz."""
    regras = sorted(((k.split(), v.split()) for k, v in PRON.items()), key=lambda r: -len(r[0]))
    out, i = [], 0
    while i < len(toks):
        for de, para in regras:
            if [limpa(x) for x in toks[i:i+len(de)]] == [limpa(x) for x in de]:
                if len(de) > 1 and len(de) != len(para): raise SystemExit(f'pronuncia.json: {de} precisa manter {len(de)} palavras')
                partes = [para] if len(de) == 1 else [[p] for p in para]
                for t, p in zip(toks[i:i+len(de)], partes):
                    fim = re.search(r'[^\w]*$', t).group()
                    out.append(p[:-1] + [p[-1] + fim])
                i += len(de); break
        else: out.append([toks[i]]); i += 1
    return out

async def um(v, i, txt):
    toks = txt.split(); grupos = falado(toks)
    c = edge_tts.Communicate(' '.join(p for g in grupos for p in g), VOZ, rate=RITMO, boundary='WordBoundary')
    ev, b = [], b''
    async for x in c.stream():
        if x['type'] == 'audio': b += x['data']
        elif x['type'] == 'WordBoundary':
            a, d, k = x['offset']/1e7, x['duration']/1e7, len(x['text'].split())
            ev += [[a+d*j/k, a+d*(j+1)/k] for j in range(k)]
    if len(ev) != sum(map(len, grupos)): raise ValueError(f'{v} fala {i+1}: a voz marcou {len(ev)} palavras e o texto tem {sum(map(len, grupos))}. Reescreva números, símbolos ou siglas por extenso.')
    r, n = [], 0
    for t, g in zip(toks, grupos): r.append([ev[n][0], ev[n+len(g)-1][1], t]); n += len(g)
    open(f'audio/{v}-{i}.mp3', 'wb').write(b); return r

async def main():
    os.makedirs('audio', exist_ok=True); out = {}
    for v, l in F.items():
        out[v] = []
        for i, t in enumerate(l):  # uma por vez: o edge-tts cai com muitas ao mesmo tempo
            for n in range(3):
                try: out[v].append(await um(v, i, t)); break
                except ValueError as e: raise SystemExit(str(e))
                except Exception:
                    if n == 2: raise
                    await asyncio.sleep(5*(n+1))
            await asyncio.sleep(.4)
        print(v, round(sum(e[-1][1]+.28 for e in out[v])+.62, 1), 's')
    json.dump(out, open('tempos.json', 'w'), ensure_ascii=False)
asyncio.run(main())
