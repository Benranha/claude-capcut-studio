"""Sons feitos so com contas: ruido filtrado vira passo, vento e asa; onda que desliza vira canto."""
from lapis import *
import wave
SR = 48000; r = np.random.default_rng(5); som = None; T0 = 0; QPS = 12
def comeca(n, qps, t0=0):
    global som, T0, QPS; som = np.zeros((int(SR*n/qps), 2)); T0, QPS = t0, qps; return som
def filtra(x, baixo, alto):
    f = np.fft.rfft(x); h = np.fft.rfftfreq(len(x), 1/SR); return np.fft.irfft(f*np.exp(-(h/alto)**4)*(1-np.exp(-(h/baixo)**4)), len(x))
def poe(x, quadro, vol, xis=640):
    i = int(max(0, (quadro-T0)/QPS)*SR); x = x[:len(som)-i]; p = min(1, max(0, xis/1280))*.7+.15; som[i:i+len(x), 0] += x*vol*math.sqrt(1-p); som[i:i+len(x), 1] += x*vol*math.sqrt(p)
def norm(x): return x/np.abs(x).max()
def passo():
    n = int(.17*SR); t = np.arange(n)/SR; g = filtra(r.normal(size=n), 900, 5200)*np.exp(-t*30)*(1+.8*np.sin(t*2*np.pi*(38+r.uniform(0, 14))))*np.minimum(1, t*160)
    return norm(norm(g)*.8+norm(filtra(r.normal(size=n), 60, 190))*np.exp(-t*45)*.6)
def piado(f0, f1, d, tr=0):
    n = int(d*SR); t = np.arange(n)/SR; f = f0+(f1-f0)*(t/d)**.7+tr*np.sin(2*np.pi*34*t); fa = 2*np.pi*np.cumsum(f)/SR; return (np.sin(fa)+.18*np.sin(2*fa))*np.sin(np.pi*t/d)**.8
def asa(): n = int(.12*SR); t = np.arange(n)/SR; return norm(filtra(r.normal(size=n), 180, 1500)*np.sin(np.pi*t/.12)**2)
def vento(vol=.035):
    n = len(som); t = np.arange(n)/SR; poe(norm(filtra(r.normal(size=n), 120, 700))*(.6+.4*np.sin(t*1.3)), T0, vol); poe(norm(filtra(r.normal(size=n), 2500, 7000)), T0, vol*.17)
def canto(q, notas, vol, x=868):
    for a, b, d, p, tr in notas: poe(piado(a, b, d, tr), q, vol, x); q += (d+p)*QPS
def fecha(mudo, saida):
    t = np.arange(len(som))/SR; s = som*np.minimum(1, np.minimum(t/.15, (t[-1]-t)/.6))[:, None]; s *= .7/np.abs(s).max(); wv = mudo.replace('.mp4', '.wav')
    with wave.open(wv, 'wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((s*32767).astype('<i2').tobytes())
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', mudo, '-i', wv, '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', saida], check=True)
