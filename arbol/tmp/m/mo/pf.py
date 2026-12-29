import resource,sys; from vuelos import *
for n,k in (('h01e',.5),('h01d',.5),('h02a',.4) if 'h02a' in V else ('h01c',.9)):
    c,s,p,to=V[n](k,3); base(); a=resource.getrusage(resource.RUSAGE_SELF).ru_utime; pinta(c,s,W=1920,H=1080,ss=1,**p); b=resource.getrusage(resource.RUSAGE_SELF).ru_utime; print(n,round(b-a,1),end=' | ')
print()
