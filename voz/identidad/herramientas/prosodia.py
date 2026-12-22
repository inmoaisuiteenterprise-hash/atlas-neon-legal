# Mide «sensación de lectura» en una narración montada (WAV): pausas, ritmo, tono y finales de frase.
# - Pausas: silencios >= 0,15 s (duración media, coeficiente de variación: CV bajo = pausas mecánicas iguales).
# - Unidades habladas entre pausas: velocidad silábica (picos de intensidad), rango de F0 por unidad, variación de velocidad entre unidades.
# - Finales: caída de energía en los últimos 150 ms antes de cada pausa (dB/150 ms; un final «seco» cae de golpe sin cola)
#   y alargamiento final (duración de la última sílaba / media).
# - Variedad melódica: desviación típica de la F0 media entre unidades y del rango por unidad (monotonía si ambas son bajas).
# Uso: python prosodia.py archivo.wav [...] → JSON por archivo
import sys, json, numpy as np, parselmouth

def analiza(w):
    s = parselmouth.Sound(w).convert_to_mono()
    inten = s.to_intensity(minimum_pitch=75, time_step=0.01)
    t = inten.xs(); I = inten.values[0]
    thr = np.percentile(I[I > 0], 95) - 28          # umbral de silencio relativo
    voz = I > thr
    # segmentos hablados / pausas (mínimo 0,15 s de pausa)
    seg, pausas, i = [], [], 0
    n = len(voz)
    while i < n:
        if voz[i]:
            j = i
            while j < n and voz[j]: j += 1
            seg.append([t[i], t[j - 1]]); i = j
        else: i += 1
    U = []
    for a, b in seg:
        if U and a - U[-1][1] < 0.15: U[-1][1] = b
        else: U.append([a, b])
    U = [u for u in U if u[1] - u[0] > 0.25]
    for k in range(1, len(U)): pausas.append(U[k][0] - U[k - 1][1])
    p = s.to_pitch_ac(time_step=0.01, pitch_floor=60, pitch_ceiling=300)
    pt = p.xs(); pf = p.selected_array["frequency"]
    med_all = np.median(pf[pf > 0])
    vel, rng, mf, caida, alarg = [], [], [], [], []
    for a, b in U:
        m = (t >= a) & (t <= b); Iu = I[m]; tu = t[m]
        # núcleos silábicos: picos de intensidad separados >= 80 ms y 2 dB sobre el valle
        pk = [k for k in range(1, len(Iu) - 1) if Iu[k] > Iu[k - 1] and Iu[k] >= Iu[k + 1] and Iu[k] > thr + 8]
        sel = []
        for k in pk:
            if not sel or tu[k] - tu[sel[-1]] > 0.08: sel.append(k)
            elif Iu[k] > Iu[sel[-1]]: sel[-1] = k
        d = b - a
        if d > 0.6 and len(sel) > 2: vel.append(len(sel) / d)
        fm = (pt >= a) & (pt <= b); f = pf[fm]; f = f[f > 0]
        if len(f) > 15:
            st = 12 * np.log2(f / med_all); rng.append(float(np.percentile(st, 90) - np.percentile(st, 10))); mf.append(float(np.median(st)))
        # caída final: energía media de los últimos 150 ms frente a los 150 ms anteriores
        e1 = I[(t > b - 0.15) & (t <= b)]; e0 = I[(t > b - 0.30) & (t <= b - 0.15)]
        if len(e1) and len(e0): caida.append(float(np.mean(e0) - np.mean(e1)))
        if len(sel) >= 3:
            ints = np.diff([tu[k] for k in sel] + [b]); alarg.append(float(ints[-1] / np.mean(ints[:-1])))
    P = np.array(pausas) if pausas else np.array([0.0])
    return dict(archivo=w.split("/")[-1], duracion=round(s.duration, 1), unidades=len(U),
                pausa_media=round(float(P.mean()), 2), pausa_cv=round(float(P.std() / (P.mean() + 1e-9)), 2), pausas_iguales_pct=round(100 * float(np.mean(np.abs(P - np.median(P)) < 0.08)), 0),
                silabas_s=round(float(np.mean(vel)), 2) if vel else None, velocidad_cv=round(float(np.std(vel) / np.mean(vel)), 3) if vel else None,
                f0_mediana=round(float(med_all), 1), rango_st_unidad=round(float(np.mean(rng)), 2) if rng else None,
                variedad_melodica_st=round(float(np.std(mf)), 2) if mf else None, variedad_rango_st=round(float(np.std(rng)), 2) if rng else None,
                caida_final_db=round(float(np.mean(caida)), 1) if caida else None, alargamiento_final=round(float(np.median(alarg)), 2) if alarg else None)

if __name__ == "__main__":
    for w in sys.argv[1:]: print(json.dumps(analiza(w), ensure_ascii=False))
