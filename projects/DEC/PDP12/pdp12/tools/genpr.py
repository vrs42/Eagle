"""Generate a PRx transcription (two register bits on one M221) from a small per-sheet spec."""
import sys
def P(x): return {'H':'A','J':'B'}[x[0]]+x[1:]
def gen(spec):
    S=spec; r=S['reg']; b0,b1=S['bits']; m=S['m221']
    def g(gate, at, **pins):
        return f'GATE {m} {gate} @{at} '+' '.join(f'{P(k)}={v}' if v.startswith('$') or v in ('NC','GND') else f'{P(k)}="{v}"' for k,v in pins.items())
    L=[f'# Transcription of D-BS-EP12-0-{r} rev {S["rev"]}  "{S["title"]}"',
       f'# Source: DEC-12-HR1B-D PDP-12 Maint. Manual Vol III (Jun 72), PDF page {S["page"]}',
       f'# Uses the PROVISIONAL dec-m M221 (pads: print H.. = A.., J.. = B..).','',
       f'SHEET EP12-0-{r} {S["rev"]} "{S["title"]}"','SCALE 1.2','',f'PART {m} M221']
    L+= [f'PART {k} {v}' for k,v in S['parts']]
    L.append('')
    X=lambda n: f'{r} {n}'
    L.append('# ---- bit %s ----'%b0)
    L.append(g('JT2','900,820',JL2='RCD EN DATA ADD H',HN1=f'IOA DATA ADD {b0} H',HV1=S.get('en_mem','RCB EN MEM 0-5 H'),HL1=f'MCS MEM {b0} H',HK1=S['en_pc'],
               HD2=S.get('en_rsw','RCD EN RSW 0-5 H'),HE2=f'CSI RSW {b0} H',HR1=S['en_ma'][0],HP1=S['en_mb'][0],HF2=f"{S.get('msc','PMA')} BMSC {b0} H",HJ1='RCA SET AC H',JT2=X(f'PARTIAL SUM {b0} L')))
    L.append(g('HP2','1500,1080',JD1='RCC EN BCL H',HT2=S.get('en_ac','RCA EN AC 0-5 H'),JH1='RCC EN-AC H',HS2='RCC EN MQ H',HR2=f'MQR MQ {b0} (1)H',HU1=f"{S.get('msc','PMA')} TMSC {b0} H",JE1='RCC EN BSE H',HP2='NC'))
    L.append(g('HH2','1850,700',HH2=X(f'ADDER {b0} L'),HH1=X(f'CARRY {b0} L')))
    L.append(g('HD1','2750,800',HE1='RCS EN SHIFT RIGHT H',HB1=S['shift_in_right'],HJ2='RCS EN NO SHIFT H',HF1='RCS EN SHIFT LEFT H',HC1='RCC EN LSW H',HD1=X(f'REG BUS {b0} H')))
    L.append(g('HA1','2650,1350',HN2=f'CSI LSW {b0} H',HM2=f'CSI LSW {b1} H',HA1=X(f'ADDRESS MATCH {S["pair"]} H')))
    L.append(g('HS1','3350,330',JF2='RCL LOAD MA H',HS1=X(f'MA {b0} (1)H'),JV1=X(f'MA {b0} (0)H')))
    L.append(g('JB1','3350,600',JA1='RCL LOAD PC H',JB1=X(f'PC {b0} (0)H')))
    L.append(g('JF1','3350,870',JC1='RCL LOAD MB H',JF1=X(f'MB {b0} (1)H'),JS1=X(f'MB {b0} (0)H')))
    L.append(g('HB2','3350,1140',HU2='RCL LOAD AC H',HB2=X(f'AC {b0} (1)H'),JU1=X(f'AC {b0} (0)H')))
    L.append('# ---- bit %s ----'%b1)
    L.append(g('JV2','900,2080',JP1=f'IOA DATA ADD {b1} H',JL1=f'MCS MEM {b1} H',JM1=f'CSI RSW {b1} H',JM2=S['en_ma'][1],JP2=S['en_mb'][1],JN1=f"{S.get('msc','PMA')} BMSC {b1} H",JV2=X(f'PARTIAL SUM {b1} L')))
    L.append(g('JH2','1500,1820',JJ1=f'MQR MQ {b1} (1)H',JK1=f"{S.get('msc','PMA')} TMSC {b1} H",JH2='NC'))
    L.append(g('HK2','2050,1950',HM1=S['carry_in'],HK2=X(f'ADDER {b1} L')))
    L.append(g('HV2','2650,2000',HL2=S['shift_in_left'],HV2=X(f'REG BUS {b1} H')))
    L.append(g('JN2','3350,1420',JN2=X(f'MA {b1} (1)H'),JK2=X(f'MA {b1} (0)H')))
    L.append(g('JE2','3350,1660',JE2=X(f'PC {b1} (0)H')))
    L.append(g('JR2','3350,1900',JR2=X(f'MB {b1} (1)H'),JR1=X(f'MB {b1} (0)H')))
    L.append(g('JJ2','3350,2140',JJ2=X(f'AC {b1} (1)H'),JD2=X(f'AC {b1} (0)H')))
    L.append('# ---- pair outputs ----')
    L.append(g('JU2','4250,1000',JU2=X(f'CARRY OK {S["pair"]} L')))
    L.append(g('JS2','4250,1650',JS2=X(f'AC-EQ MB {S["pair2"]} L')))
    L.append('# ---- other modules ----')
    L+= S['extra']
    L.append('')
    L+= ['NOTE The M221 (%s) is drawn with its internals: the source-select, function-select, adder, shift-mux, flip-flop, carry-OK and AC=MB logic. Only lettered pins are module pins; unlettered gate inputs are internal.'%S['m221slots'],
         'NOTE Pins shared by both bits (JL2 HV1 HK1 HD2 HJ1, JD1 HT2 JH1 HS2 JE1, HE1 HJ2 HF1 HC1, flop clocks JF2 JA1 JC1 HU2) are drawn on both bits on the print; here they are on the bit-%s gates only.'%b0,
         'NOTE HP2 and JH2 (function-select outputs) feed the adders internally and are left unconnected outside.']
    L+= S.get('notes',[])
    return '\n'.join(L)+'\n'
if __name__=='__main__':
    import importlib.util
    sp=importlib.util.spec_from_file_location('s',sys.argv[1]); mod=importlib.util.module_from_spec(sp); sp.loader.exec_module(mod)
    open(sys.argv[2],'w').write(gen(mod.SPEC))
