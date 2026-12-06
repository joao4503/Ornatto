"""Estimativa preliminar de investimento (ordem de grandeza, ±25 %). Base: CUB/m² Sinduscon-MG atualizado pelo R8-N e
referências de mercado. Valores em R$ de dez/2026, sem BDI de terceiros onde indicado. Não substitui orçamento executivo."""
from model import *
from draw import br

# CUB-MG abr/2025 (tabela Sinduscon-MG) atualizado pela variação do R8-N até jun/2026 (2.333,48 → 2.548,33)
F_CUB = 2548.33 / 2333.48
CUB = {k: v * F_CUB for k, v in dict(GI=1238.72, R1N=2818.52, R1A=3511.46, CSL8N=2292.76, CSL8A=2523.37).items()}

A = lambda ids: sum(RM[i]['area'] for i in ids)
AREA = dict(
    galpao=RM['25']['area'],
    adm=A(['01', '02', '03', '06', '07', '08', '09', '10', '11', '12']),
    prova=A(['04', '05']),
    torra=A(['13', '14', '15', '16', '17', '18', '19', '20', '21', '22', '23', '24']),
    resid=sum(r['area'] for r in R if r['pav'] == 'S' and r['id'] != 'S9'),
    terraco=RM['S9']['area'],
    marquise=(MARQUISE['x1'] - MARQUISE['x0']) * (MARQUISE['y1'] - MARQUISE['y0']),
)
# (descrição, base de cálculo, econômica, intermediária, sofisticada)
def L(nome, base, e, i, s): return dict(nome=nome, base=base, v=(e, i, s))
g = AREA['galpao']
GAL = (1.20 * CUB['GI'], 1.45 * CUB['GI'], 1.85 * CUB['GI'])          # galpão de PD 8,5 m, piso industrial, poços e bases
ITENS = [
    L('Construção industrial (galpão: fundações, piso industrial, poços, bases, alvenarias, portões)', f'{br(g,0)} m² × 55 % de {br(GAL[0],0)}–{br(GAL[2],0)} R$/m²',
      *[0.55 * g * v for v in GAL]),
    L('Estrutura metálica (galpão, marquise atirantada, plataformas, escadas e guarda-corpos)', f'{br(g,0)} m² × 45 % + marquise {br(AREA["marquise"],0)} m² + plataformas',
      *[0.45 * g * v + AREA['marquise'] * m + p for v, m, p in zip(GAL, (900, 1200, 1600), (30000, 45000, 65000))]),
    L('Linha de rebeneficiamento: moegas, elevadores E1–E3, bicas, montagem das máquinas existentes', 'aço das moegas + 3 elevadores + transferência', 130000, 185000, 260000),
    L('Área administrativa e comercial (recepção, café, escritório, WCs, passarela)', f'{br(AREA["adm"],0)} m² × CUB comercial',
      *[AREA['adm'] * v for v in (CUB['CSL8N'], 1.20 * CUB['CSL8N'], 1.45 * CUB['CSL8A'])]),
    L('Área de prova e amostras (obra + marcenaria técnica, osmose, controle de umidade)', f'{br(AREA["prova"],0)} m² + mobiliário técnico',
      *[AREA['prova'] * v + f for v, f in zip((CUB['CSL8N'], 1.25 * CUB['CSL8N'], 1.5 * CUB['CSL8A']), (25000, 45000, 85000))]),
    L('Área de torra, envase e apoio (obra civil do bloco, gás, chaminé, portas corta-fogo)', f'{br(AREA["torra"],0)} m² × 1,45–2,2 CUB GI + gás/chaminé',
      *[AREA['torra'] * v + f for v, f in zip((1.45 * CUB['GI'], 1.75 * CUB['GI'], 2.2 * CUB['GI']), (25000, 40000, 60000))]),
    L('Equipamentos de envase (sem o torrador)', 'semiautomático → automático', 45000, 120000, 350000),
    L('Segundo pavimento — residência (2 suítes, estar, terraço)', f'{br(AREA["resid"],0)} m² × CUB R-1 + terraço',
      *[AREA['resid'] * v + AREA['terraco'] * v * 0.45 for v in (0.90 * CUB['R1N'], 1.00 * CUB['R1N'], 1.10 * CUB['R1A'])]),
    L('Instalações elétricas e hidráulicas industriais, climatização e incêndio (complementares ao CUB)', 'entrada de energia, QGBT/CCM, SPDA, AC, hidrantes/alarme', 150000, 240000, 380000),
    L('Sistemas de aspiração e exaustão (filtro de mangas, dutos, exaustão da torra, ventilação)', 'filtro + dutos + exaustores', 90000, 150000, 260000),
    L('Acabamentos especiais e fachada (painéis, brises, pele de vidro, letreiro, paisagismo)', 'acima do padrão CUB', 70000, 140000, 260000),
]
SUB = [sum(it['v'][k] for it in ITENS) for k in range(3)]
PROJ = [s * p for s, p in zip(SUB, (0.05, 0.065, 0.08))]
CONT = [(s + p) * 0.10 for s, p in zip(SUB, PROJ)]
TOTAL = [s + p + c for s, p, c in zip(SUB, PROJ, CONT)]
AREA_CONSTR = sum(r['area'] for r in R if r['id'] != 'S9')

# torrador: referências públicas (anúncios), apenas ordem de grandeza
TORRA_REF = [('15 kg/batelada (usado)', 51900, 'Unimaq 15 kg anunciado em Araguari-MG (MF Rural)'),
             ('30 kg/batelada (novo)', 196500, 'Caloratto 30, Espírito Santo do Pinhal-SP (MF Rural)'),
             ('60 kg/batelada (novo)', 329400, 'Caloratto 60, Espírito Santo do Pinhal-SP (MF Rural)')]

def brl(v): return 'R$ ' + br(round(v / 1000) * 1000, 0)
if __name__ == '__main__':
    print({k: round(v) for k, v in CUB.items()})
    print({k: round(v, 1) for k, v in AREA.items()})
    for it in ITENS: print(it['nome'][:50], [brl(v) for v in it['v']])
    print('sub', [brl(v) for v in SUB]); print('total', [brl(v) for v in TOTAL]); print('R$/m²', [round(v / AREA_CONSTR) for v in TOTAL], AREA_CONSTR)
