import json, sys, os
sys.path.insert(0, os.path.dirname(__file__)); from textos import CASTING, PRUEBA
D = sys.argv[1]; os.makedirs(D, exist_ok=True)
REF_EN_B = dict(ref="refs/ref_obscurna_en_b.wav", ref_text="And then they see it. A tent. Half collapsed, half buried in snow. There's no one inside. The backpacks are still there. The food. Their boots…")
REF_ES_L2 = dict(ref="refs/ref_vox4_l2.wav", ref_text="París, mil novecientos veinticinco. Un hombre muy elegante acaba de vender la Torre Eiffel. Siete mil toneladas de hierro. Y no era suya. Lo más increíble no es que el comprador picara. Es que, además, le pagó un soborno. Hoy te explico por qué ese soborno fue justo lo que le convenció.")
CAND = {   # candidato: (referencia, {idioma: xvec})
 "A": (REF_EN_B, {"en": False, "es": True}),      # ancla = voz aprobada de Andrée; ES solo con la huella de timbre
 "Ai": (REF_EN_B, {"es": False}),                 # variante técnica: ES continuando la referencia inglesa (ICL) para medir el arrastre de acento
 "B": (REF_ES_L2, {"es": False, "en": True}),     # ancla = voz aprobada de OSCURNA; EN solo con la huella
}
sel = sys.argv[2].split(",") if len(sys.argv) > 2 else list(CAND)
out = []
for c in sel:
    ref, idis = CAND[c]
    for idi, xv in idis.items():
        for parte, T in (("cast", CASTING), ("prueba", PRUEBA)):
            g = dict(modo="clon", idioma="English" if idi == "en" else "Spanish", xvec=xv, tomas=3, semilla=3000, bloques=T[idi], **ref)
            n = f"{c}_{idi}_{parte}"; json.dump(g, open(f"{D}/{n}.json", "w"), ensure_ascii=False, indent=1); out.append(n)
print(json.dumps(out))
