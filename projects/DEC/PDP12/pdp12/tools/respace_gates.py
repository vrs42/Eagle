"""Respace gates of redrawn devices so the library device view does not overlap.
Only devices whose gate names were changed in the 2026-12-08 redraws are touched."""
import sys, re
lib=sys.argv[1]
P={
 'M212':{'D1':(0,0),'F1':(0,-38.1),'H2':(0,-76.2),'H1':(0,-114.3),'K2':(0,-152.4),'K1':(0,-190.5),
         'G$P1':(60.96,10.16),'G$T1':(71.12,10.16)},
 'M169':{'A1':(0,0),'K1':(0,-38.1),'M1':(0,-76.2),'V2':(0,-114.3),'G$P1':(55.88,10.16),'G$T1':(66.04,10.16)},
 'M127':{'J2':(0,0),'V2':(0,-40.64),'P2':(0,-81.28),'V1':(35.56,-15.24),'G$P1':(55.88,10.16),'G$T1':(66.04,10.16)},
 'M221':{'HD1':(0,0),'HV2':(0,-76.2),
         'HS1':(15.24,-152.4),'JB1':(55.88,-152.4),'JF1':(96.52,-152.4),'HB2':(137.16,-152.4),'JN2':(177.8,-152.4),
         'JE2':(15.24,-182.88),'JR2':(55.88,-182.88),'JJ2':(96.52,-182.88),
         'HA1':(254,0),'JS2':(254,-40.64),'JU2':(254,-81.28),'HP2':(287.02,0),'JH2':(287.02,-5.08)},
}
s=open(lib,encoding='utf-8').read(); n=0
for dev,m in P.items():
    i=s.index('<deviceset name="%s"'%dev); j=s.index('</gates>',i); blk=s[i:j]
    def f(mo):
        global n
        if mo.group(1) not in m: return mo.group(0)
        n+=1; x,y=m[mo.group(1)]
        return re.sub(r'x="[^"]*" y="[^"]*"','x="%g" y="%g"'%(x,y),mo.group(0),count=1)
    s=s[:i]+re.sub(r'<gate name="([^"]+)"[^>]*>',f,blk)+s[j:]
open(lib,'w',encoding='utf-8').write(s); print('moved',n)
