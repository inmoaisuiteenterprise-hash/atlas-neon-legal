import json, sys
D = sys.argv[1]
INSTR = ("A male documentary narrator in his mid-thirties. Warm, medium-low voice with natural depth, not a deep bass: a rounded, subtly velvety "
         "and slightly dark timbre, balanced chest and mouth resonance, crisp clear consonants. Close to a studio microphone, intimate and present. "
         "Serene, intelligent and curious, with calm, quiet authority and no arrogance, like someone who has investigated the story himself and is "
         "explaining it clearly to one listener. Natural conversational pacing with varied intonation and discreet, natural breaths. Clear neutral "
         "English pronunciation. Emotionally restrained. Never theatrical, never a movie-trailer voice, no whispering, no rasp.")
TXT = ("The first thing you notice is how ordinary it looks. A page of handwritten notes, a date in the corner, a few words crossed out. "
       "Nothing about it suggests that anyone would still be asking questions about it a century later.")
g = dict(modo="diseno", idioma="English", instruct=INSTR, tomas=6, semilla=5100, bloques=[{"id": "ref", "texto": TXT, "pausa": 0}])
json.dump(g, open(f"{D}/C_diseno.json", "w"), ensure_ascii=False, indent=1); print('"C_diseno"')
