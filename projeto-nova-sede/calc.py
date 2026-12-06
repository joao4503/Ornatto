import math, json

RHO = 650.0          # kg/m3 densidade aparente adotada (café beneficiado verde, a granel) - premissa conservadora
SACA = 60.0          # kg
ANG = 55.0           # graus, inclinação das paredes da moega em relação à horizontal
FOLGA = 1.10         # 10% de volume livre (borda)

def tremonha(L, d, ang=ANG):
    """moega quadrada: parte prismática L x L + tronco de pirâmide até a boca d x d"""
    Hc = (L - d) / 2 * math.tan(math.radians(ang))
    A1, A2 = L * L, d * d
    Vc = Hc / 3 * (A1 + A2 + math.sqrt(A1 * A2))
    vale = math.degrees(math.atan(math.tan(math.radians(ang)) / math.sqrt(2)))
    return Hc, Vc, vale

def moega(nome, sacas, L, d, vazao_sch, func):
    m = sacas * SACA
    v_util = m / RHO
    v_total = v_util * FOLGA
    Hc, Vc, vale = tremonha(L, d)
    Hp = max(0.0, (v_total - Vc) / (L * L))
    Hp = math.ceil(Hp * 20) / 20          # arredonda para 5 cm
    v_geom = Vc + Hp * L * L
    cap_real = v_geom / FOLGA * RHO / SACA
    aut = sacas / vazao_sch * 60 if vazao_sch else None
    return dict(nome=nome, func=func, sacas=sacas, massa=m, v_util=v_util, v_total=v_total, L=L, d=d,
                Hc=Hc, Vc=Vc, Hp=Hp, H=Hc + Hp, v_geom=v_geom, cap_real=cap_real, vale=vale,
                vazao=vazao_sch, aut=aut)

# ---------------- capacidade ----------------
Q_SAT_NOM = 30.0       # sc/h nominal informada (entrada da eletrônica)
EF_OP = 0.80           # eficiência operacional adotada
REJ_SAT = 0.07         # rejeito da eletrônica (premissa, varia por lote: 3–12%)
REND_DENS = 0.80       # fração da densimétrica que segue para a eletrônica (premissa: 70–90%)
REJ_CAT = 0.01         # perdas no catador (pedras/impurezas)
MARG = 1.20            # margem de alimentação a montante

Q_dens = Q_SAT_NOM / REND_DENS                 # alimentação da densimétrica
Q_pen = Q_dens * MARG                          # catador + peneiras (vazão de projeto)
Q_out = Q_SAT_NOM * (1 - REJ_SAT)              # aceito na saída da eletrônica
Q_rej = Q_SAT_NOM * REJ_SAT

cap = dict(Q_sat=Q_SAT_NOM, Q_sat_op=Q_SAT_NOM * EF_OP, kgh=Q_SAT_NOM * SACA, kgh_op=Q_SAT_NOM * SACA * EF_OP,
           Q_dens=Q_dens, Q_pen=Q_pen, Q_out=Q_out, Q_rej=Q_rej,
           turnos={h: (Q_SAT_NOM * h, Q_SAT_NOM * EF_OP * h) for h in (8, 10, 12)},
           elev_rec=Q_pen * 1.25 * SACA / 1000, elev_sat=Q_dens * 1.25 * SACA / 1000)

M = [
    moega('Moega 1 — Recebimento', 30, 1.60, 0.25, Q_pen, 'Recebe o café bruto (big bag ou sacaria) e alimenta o catador de pedras.'),
    moega('Moega 2 — Entrada da densimétrica', 20, 1.40, 0.25, Q_dens, 'Pulmão da fração de peneira escolhida; alimentação uniforme da mesa.'),
    moega('Moega 3 — Repasse da densimétrica (pé do elevador)', 6, 1.00, 0.25, Q_dens, 'Recebe a fração "boa" da mesa e alimenta o elevador até a eletrônica.'),
    moega('Moega 4 — Entrada da Satake', 25, 1.50, 0.25, Q_SAT_NOM, 'Pulmão principal da linha: garante a eletrônica sempre cheia.'),
    moega('Moega 5A — Repasse da eletrônica (aceito)', 15, 1.20, 0.25, Q_out, 'Café aprovado; descarga direta no ensaque sobre balança.'),
    moega('Moega 5B — Repasse da eletrônica (rejeito)', 6, 1.00, 0.25, Q_rej, 'Rejeito separado; acumula para repasse em campanha ou ensaque.'),
]
if __name__ == '__main__':
    print(json.dumps(cap, indent=1, default=str))
    for m in M:
        print('%-50s L=%.2f Hc=%.2f Hp=%.2f H=%.2f Vg=%.2f cap=%.1f sc aut=%s vale=%.1f' % (m['nome'], m['L'], m['Hc'], m['Hp'], m['H'], m['v_geom'], m['cap_real'], m['aut'] and round(m['aut']), m['vale']))
