"""NOVA SEDE ORNATTO — modelo geométrico único.
Plantas, cortes, fachadas, 3D e DXF saem TODOS deste arquivo.
Eixos: x = largura do terreno (0 = divisa oeste, 15 = divisa leste); y = profundidade (0 = alinhamento da RUA A / principal,
72 = alinhamento da RUA B / serviço); z = altura (0 = piso acabado do térreo).
Lotes 15 × 36 m fundo com fundo (confirmado pelo cliente) → terreno 15 × 72 m, plano."""
import math
from calc import moega, RHO

LOTE = dict(W=15.0, L=72.0)
DIVISA_LOTES = 36.0

# ---------------------------------------------------------------- faixas ao longo do terreno (premissas de implantação)
FX = dict(recuo_a=(0, 5), social=(5, 20), patio=(20, 23), torra=(23, 37), apoio=(37, 42), galpao=(42, 63), patio_b=(63, 72))
PASSAGEM = dict(x0=12.8, x1=15.0, y0=0.0, y1=23.0)       # passagem de serviço descoberta (leste)

# ---------------------------------------------------------------- volumes (para cobertura, fachadas e massa)
# nome, x0,x1,y0,y1, z_topo_laje/telha, z_platibanda, cor (setor)
BLOCOS = [
    dict(k='social', nome='Bloco social — térreo comercial + residência', x0=0, x1=12.8, y0=5, y1=20, z=6.80, plat=7.60, pav=2),
    dict(k='torre', nome='Torre da escada (marco da fachada, caixa d’água no topo)', x0=0, x1=2.8, y0=5, y1=10.2, z=8.40, plat=8.60, pav=2),
    dict(k='link', nome='Passarela de vidro', x0=6.8, x1=8.2, y0=20, y1=23, z=3.40, plat=3.60, pav=1),
    dict(k='torra', nome='Bloco torra · envase · apoio', x0=0, x1=15, y0=23, y1=42, z=6.40, plat=7.00, pav=1),
    dict(k='galpao', nome='Galpão de rebeneficiamento', x0=0, x1=15, y0=42, y1=63, z=9.90, plat=10.50, pav=1),
]
LAJE_T = 3.80         # nível do 2º pavimento (piso acabado)
FORRO_T = 3.20        # forro do térreo social
GALPAO_LIVRE = 8.50   # pé-direito livre sob o banzo inferior das tesouras
GALPAO_BEIRAL = 9.50  # topo dos pilares / apoio das tesouras
MARQUISE = dict(x0=2.8, x1=15.0, y0=63.0, y1=69.0, z=5.60)

SETOR = {  # cor de preenchimento em planta, cor 3D
    'social':  dict(nome='Administrativo e comercial', c='#efe3cc', c3=0xe9dcc3),
    'qual':    dict(nome='Qualidade e avaliação sensorial', c='#dfe8d6', c3=0xdfe7d5),
    'torra':   dict(nome='Torra', c='#f2d6c2', c3=0xeed2bd),
    'envase':  dict(nome='Envase e produto acabado', c='#f6e8c6', c3=0xf3e4bf),
    'apoio':   dict(nome='Apoio / funcionários', c='#dbe6ef', c3=0xd9e4ee),
    'tec':     dict(nome='Técnico', c='#d9dbe0', c3=0xd2d5db),
    'rebenef': dict(nome='Rebeneficiamento', c='#e7e9e2', c3=0xdcdfd6),
    'circ':    dict(nome='Circulação', c='#f4f2ed', c3=0xeeebe4),
    'resid':   dict(nome='Residencial (2º pav.)', c='#e9e1ef', c3=0xebe6ee),
    'ext':     dict(nome='Área externa', c='#ffffff', c3=0xffffff),
}

# ---------------------------------------------------------------- AMBIENTES
# id, nome, setor, pavimento ('T' térreo / 'S' superior), polígono (sentido qualquer), pé-direito (forro) e piso
R = []
def room(i, nome, setor, pav, pts, h, piso='porcelanato', obs=''):
    if len(pts) == 4 and isinstance(pts[0], (int, float)):
        x0, x1, y0, y1 = pts; pts = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    R.append(dict(id=i, nome=nome, setor=setor, pav=pav, pts=pts, h=h, piso=piso, obs=obs))

# --- TÉRREO · bloco social (y 5–20)
room('01', 'Hall / Recepção', 'social', 'T', (2.8, 8.2, 5.0, 13.6), 3.20, 'porcelanato 120×120 + tapete')
room('02', 'Sala de café Ornatto (cafeteria)', 'social', 'T', (8.2, 12.8, 10.6, 15.2), 3.20, 'porcelanato')
room('03', 'Escritório administrativo', 'social', 'T', (8.2, 12.8, 5.0, 10.6), 2.90, 'vinílico madeira')
room('04', 'Sala de prova (cupping)', 'qual', 'T', [(0, 16.6), (2.6, 16.6), (2.6, 13.6), (6.8, 13.6), (6.8, 20.0), (0, 20.0)], 3.00, 'porcelanato claro')
room('05', 'Sala de amostras', 'qual', 'T', (0.0, 2.6, 13.6, 16.6), 2.70, 'porcelanato claro')
room('06', 'Circulação', 'circ', 'T', (6.8, 8.2, 13.6, 20.0), 2.70, 'porcelanato')
room('07', 'WC PNE masc.', 'social', 'T', (8.2, 10.5, 15.2, 17.6), 2.60, 'porcelanato')
room('08', 'WC PNE fem.', 'social', 'T', (8.2, 10.5, 17.6, 20.0), 2.60, 'porcelanato')
room('09', 'Copa de apoio da cafeteria', 'social', 'T', (10.5, 12.8, 15.2, 20.0), 2.60, 'porcelanato')
room('10', 'Escada privativa (residência)', 'resid', 'T', (0.0, 2.8, 5.0, 10.2), 3.80, 'granito')
room('11', 'Depósito / DML', 'social', 'T', (0.0, 2.8, 10.2, 13.6), 2.60, 'porcelanato')
# --- passarela
room('12', 'Passarela de vidro (acesso controlado)', 'circ', 'T', (6.8, 8.2, 20.0, 23.0), 3.00, 'porcelanato')
# --- bloco torra e envase (y 23–37)
room('13', 'Laboratório de CQ da torra', 'qual', 'T', (0.0, 3.4, 23.0, 27.0), 3.00, 'epóxi')
room('14', 'Refeitório / copa dos funcionários', 'apoio', 'T', (3.4, 6.8, 23.0, 27.0), 3.00, 'porcelanato')
room('15', 'Sala de torrefação', 'torra', 'T', (0.0, 6.8, 27.0, 37.0), 6.00, 'epóxi / uretano antiderrapante')
room('16', 'Corredor técnico (limpo)', 'circ', 'T', (6.8, 8.2, 23.0, 40.6), 3.00, 'epóxi')
room('17', 'Estoque de produto acabado e expedição', 'envase', 'T', (8.2, 15.0, 23.0, 26.6), 3.20, 'epóxi')
room('18', 'Envase e embalagem', 'envase', 'T', (8.2, 15.0, 26.6, 31.8), 3.20, 'epóxi')
room('19', 'Descanso e moagem', 'envase', 'T', (8.2, 15.0, 31.8, 37.0), 3.20, 'epóxi')
# --- faixa de apoio (y 37–42)
room('20', 'Sala técnica (QGBT, CCM, ar comprimido)', 'tec', 'T', (0.0, 4.8, 37.0, 42.0), 3.60, 'concreto')
room('21', 'Transferência de café verde', 'torra', 'T', (4.8, 6.8, 37.0, 42.0), 3.60, 'concreto')
room('22', 'Antecâmara', 'circ', 'T', (6.8, 8.2, 40.6, 42.0), 3.00, 'epóxi')
room('23', 'Vestiário masculino', 'apoio', 'T', (8.2, 15.0, 37.0, 39.5), 2.70, 'porcelanato')
room('24', 'Vestiário feminino', 'apoio', 'T', (8.2, 15.0, 39.5, 42.0), 2.70, 'porcelanato')
# --- galpão
room('25', 'Galpão de rebeneficiamento', 'rebenef', 'T', (0.0, 15.0, 42.0, 63.0), GALPAO_LIVRE, 'piso industrial de concreto polido')

# --- 2º PAVIMENTO · residência (z = +3,80)
room('S1', 'Escada privativa', 'resid', 'S', (0.0, 2.8, 5.0, 10.2), 2.80, 'granito')
room('S2', 'Estar / copa', 'resid', 'S', (2.8, 8.2, 5.0, 11.6), 2.80, 'vinílico madeira')
room('S3', 'Suíte 1', 'resid', 'S', [(8.2, 5.0), (12.8, 5.0), (12.8, 9.4), (10.6, 9.4), (10.6, 11.6), (8.2, 11.6)], 2.80, 'vinílico madeira')
room('S4', 'Banho suíte 1', 'resid', 'S', (10.6, 12.8, 9.4, 11.6), 2.50, 'porcelanato')
room('S5', 'Circulação íntima', 'circ', 'S', (2.8, 12.8, 11.6, 13.0), 2.60, 'vinílico madeira')
room('S6', 'Lavanderia', 'resid', 'S', (0.0, 2.8, 10.2, 13.0), 2.60, 'porcelanato')
room('S7', 'Suíte 2', 'resid', 'S', [(9.0, 13.0), (12.8, 13.0), (12.8, 20.0), (6.8, 20.0), (6.8, 15.6), (9.0, 15.6)], 2.80, 'vinílico madeira')
room('S8', 'Banho suíte 2', 'resid', 'S', (6.8, 9.0, 13.0, 15.6), 2.50, 'porcelanato')
room('S9', 'Terraço coberto (pergolado)', 'ext', 'S', (0.0, 6.8, 13.0, 20.0), 2.80, 'deck de madeira')

def area(pts):
    a = 0
    for (x1, y1), (x2, y2) in zip(pts, pts[1:] + pts[:1]): a += x1 * y2 - x2 * y1
    return abs(a) / 2
def centroid(pts):
    A = 0; cx = cy = 0
    for (x1, y1), (x2, y2) in zip(pts, pts[1:] + pts[:1]):
        c = x1 * y2 - x2 * y1; A += c; cx += (x1 + x2) * c; cy += (y1 + y2) * c
    A /= 2
    return cx / (6 * A), cy / (6 * A)
def bbox(pts):
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
    return min(xs), max(xs), min(ys), max(ys)
for r in R:
    r['area'] = area(r['pts'])
RM = {r['id']: r for r in R}

# ---------------------------------------------------------------- ABERTURAS
# o: 'h' (parede paralela a x, em y=c) ou 'v' (parede paralela a y, em x=c); a0–a1 trecho ao longo da parede
# tipo: porta | porta2 (2 folhas) | vidro (porta pivotante vidro) | correr | rapida (enrolar rápida) | portao | cf (corta-fogo) | vao (sem folha)
#        janela | pele (vidro piso-teto) | balcao (abertura sobre bancada) | alta (basculante alto)
O = []
def op(pav, o, c, a0, a1, tipo, sill=0.0, head=2.10, sw=1, nome=''):
    O.append(dict(pav=pav, o=o, c=c, a0=a0, a1=a1, tipo=tipo, sill=sill, head=head, sw=sw, nome=nome))
J = dict(sill=1.00, head=2.40)
# fachada principal (y=5)
op('T', 'h', 5.0, 0.6, 1.6, 'porta', 0, 2.40, sw=1, nome='Acesso privativo da residência')
op('T', 'h', 5.0, 4.6, 6.4, 'vidro', 0, 2.80, sw=1, nome='Entrada principal (porta pivotante de vidro)')
op('T', 'h', 5.0, 3.0, 4.4, 'pele', 0, 3.20)
op('T', 'h', 5.0, 6.6, 8.0, 'pele', 0, 3.20)
op('T', 'h', 5.0, 8.6, 12.4, 'janela', 0.90, 2.70)
# leste (x=12.8) — voltada para a passagem
op('T', 'v', 12.8, 6.0, 9.6, 'janela', 0.90, 2.70)
op('T', 'v', 12.8, 11.4, 14.4, 'janela', 1.10, 2.40)
op('T', 'v', 12.8, 16.0, 17.4, 'alta', 1.60, 2.30)
op('T', 'v', 12.8, 18.9, 19.8, 'porta', 0, 2.10, sw=-1, nome='Serviço da copa (lixo/insumos)')
# pátio (y=20)
op('T', 'h', 20.0, 0.5, 6.3, 'janela', 0.90, 2.60, nome='Visual do jardim — luz difusa da sala de prova')
op('T', 'h', 20.0, 6.9, 8.1, 'vidro', 0, 2.40, sw=1, nome='Porta com controle de acesso')
op('T', 'h', 20.0, 10.9, 12.3, 'alta', 1.60, 2.30)
# internas social
op('T', 'v', 8.2, 9.3, 10.2, 'vidro', 0, 2.40, sw=1)                     # hall → escritório
op('T', 'v', 8.2, 11.0, 13.4, 'balcao', 1.05, 2.60)                       # balcão café → hall
op('T', 'v', 8.2, 14.2, 15.0, 'porta', 0, 2.10, sw=-1)                   # circulação → café (barista)
op('T', 'h', 13.6, 6.8, 8.2, 'vao', 0, 2.70)                              # hall → circulação
op('T', 'h', 13.6, 5.0, 6.6, 'vidro', 0, 2.40, sw=-1, nome='Entrada da sala de prova')
op('T', 'v', 2.8, 10.9, 11.8, 'porta', 0, 2.10, sw=1)                    # DML
op('T', 'h', 16.6, 0.9, 1.8, 'porta', 0, 2.10, sw=-1)                    # prova → amostras
op('T', 'v', 6.8, 17.2, 18.1, 'porta', 0, 2.10, sw=-1)                   # circulação → prova
op('T', 'v', 8.2, 16.0, 16.9, 'porta', 0, 2.10, sw=1)                    # WC masc
op('T', 'v', 8.2, 18.5, 19.4, 'porta', 0, 2.10, sw=1)                    # WC fem
op('T', 'h', 15.2, 11.3, 12.2, 'porta', 0, 2.10, sw=-1)                  # café → copa
# passarela (vidro dos dois lados)
op('T', 'v', 6.8, 20.1, 22.9, 'pele', 0, 2.90)
op('T', 'v', 8.2, 20.1, 20.9, 'pele', 0, 2.90)
op('T', 'v', 8.2, 21.0, 21.9, 'vidro', 0, 2.40, sw=1, nome='Entrada de funcionários (vinda da passagem)')
op('T', 'v', 8.2, 22.0, 22.9, 'pele', 0, 2.90)
op('T', 'h', 23.0, 6.9, 8.1, 'vidro', 0, 2.40, sw=-1)
# bloco torra — face do pátio (y=23)
op('T', 'h', 23.0, 0.5, 2.9, 'janela', 1.00, 2.40)
op('T', 'h', 23.0, 3.8, 6.4, 'janela', 0.90, 2.40)
op('T', 'h', 23.0, 13.0, 14.7, 'correr', 0, 2.40, nome='Expedição de produto acabado → Rua A')
# corredor técnico
op('T', 'v', 6.8, 25.7, 26.6, 'porta', 0, 2.10, sw=1)                    # refeitório
op('T', 'v', 6.8, 27.8, 29.0, 'cf', 0, 2.10, sw=1, nome='Porta corta-fogo P-60 c/ visor')
op('T', 'v', 6.8, 30.2, 34.2, 'janela', 1.00, 2.40, nome='Visor de vidro (rota de visitação)')
op('T', 'v', 8.2, 24.0, 25.0, 'porta', 0, 2.10, sw=-1)                   # estoque
op('T', 'v', 8.2, 27.4, 28.4, 'porta', 0, 2.10, sw=-1)                   # envase
op('T', 'v', 8.2, 28.8, 31.4, 'janela', 1.00, 2.40, nome='Visor do envase')
op('T', 'v', 8.2, 33.0, 34.0, 'porta', 0, 2.10, sw=-1)                   # descanso
op('T', 'h', 27.0, 1.2, 2.1, 'porta', 0, 2.10, sw=1)                     # lab → torra
op('T', 'h', 27.0, 2.3, 3.2, 'janela', 1.00, 2.20)                        # visor lab
op('T', 'h', 26.6, 10.4, 12.0, 'porta2', 0, 2.10, sw=1)                  # envase → estoque
op('T', 'h', 31.8, 12.9, 14.5, 'porta2', 0, 2.10, sw=-1)                 # descanso → envase
op('T', 'h', 37.0, 5.0, 6.6, 'rapida', 0, 2.60, nome='Porta rápida (enrolar)')
# apoio
op('T', 'h', 40.6, 6.9, 8.1, 'porta', 0, 2.10, sw=1, nome='Antecâmara')
op('T', 'v', 8.2, 37.6, 38.5, 'porta', 0, 2.10, sw=-1)                   # vest. masc
op('T', 'v', 8.2, 39.6, 40.5, 'porta', 0, 2.10, sw=-1)                   # vest. fem
# galpão
op('T', 'h', 42.0, 6.9, 8.1, 'porta', 0, 2.10, sw=1)                     # antecâmara → galpão
op('T', 'h', 42.0, 5.0, 6.6, 'rapida', 0, 2.60)                           # transferência → galpão
op('T', 'h', 42.0, 0.5, 1.5, 'porta', 0, 2.10, sw=1)                     # sala técnica
op('T', 'h', 63.0, 5.2, 10.2, 'portao', 0, 5.00, nome='Portão de recebimento e expedição 5,0 × 5,0 m')
op('T', 'h', 63.0, 12.3, 13.3, 'porta', 0, 2.10, sw=1, nome='Entrada de funcionários (Rua B)')
for a in (0.6, 3.2, 10.6, 13.0):
    op('T', 'h', 63.0, a, a + 1.8, 'alta', 6.40, 9.00)
for a in (0.6, 3.6, 6.6, 9.6, 12.6):
    op('T', 'h', 42.0, a, a + 2.0, 'alta', 7.40, 9.10)            # lanternim frontal acima do bloco de apoio

# 2º pavimento
op('S', 'h', 5.0, 3.1, 6.9, 'pele', 0.0, 2.70, nome='Esquadria piso-teto com guarda-corpo de vidro (atrás de brises de madeira)')
op('S', 'v', 12.8, 5.8, 8.6, 'janela', 1.00, 2.50)
op('S', 'v', 12.8, 10.0, 11.0, 'alta', 1.60, 2.30)
op('S', 'v', 12.8, 14.4, 18.6, 'janela', 0.90, 2.50)
op('S', 'h', 20.0, 9.6, 12.2, 'janela', 1.00, 2.50)
op('S', 'v', 2.8, 5.2, 6.1, 'porta', 0, 2.10, sw=1)                      # escada → estar
op('S', 'h', 11.6, 2.8, 8.2, 'vao', 0, 2.60)                              # estar aberto p/ circulação
op('S', 'h', 11.6, 8.6, 9.5, 'porta', 0, 2.10, sw=-1)                    # suíte 1
op('S', 'v', 10.6, 10.0, 10.8, 'porta', 0, 2.10, sw=-1)                  # banho 1
op('S', 'h', 13.0, 10.0, 10.9, 'porta', 0, 2.10, sw=1)                   # suíte 2
op('S', 'h', 15.6, 7.4, 8.2, 'porta', 0, 2.10, sw=1)                     # banho 2
op('S', 'v', 2.8, 11.8, 12.7, 'porta', 0, 2.10, sw=1)                    # lavanderia
op('S', 'h', 13.0, 3.0, 5.6, 'correr', 0, 2.40, nome='Porta de correr para o terraço')
op('S', 'v', 6.8, 16.2, 19.4, 'correr', 0, 2.40)                          # suíte 2 → terraço

# ---------------------------------------------------------------- PAREDES (geradas das bordas dos ambientes)
def _walls(pav):
    segs = []
    rooms = [r for r in R if r['pav'] == pav and not (pav == 'S' and r['id'] == 'S9')]
    for r in rooms:
        p = r['pts']
        for (x1, y1), (x2, y2) in zip(p, p[1:] + p[:1]):
            if abs(y1 - y2) < 1e-6: segs.append(('h', round(y1, 3), min(x1, x2), max(x1, x2)))
            else: segs.append(('v', round(x1, 3), min(y1, y2), max(y1, y2)))
    # quebra nos pontos de todos os segmentos colineares e testa cada pedaço
    out = []
    def inside(px, py):
        for r in rooms:
            if pip(px, py, r['pts']): return True
        return False
    keys = {}
    for o, c, a, b in segs: keys.setdefault((o, c), []).append((a, b))
    for (o, c), iv in keys.items():
        cuts = sorted(set([v for ab in iv for v in ab]))
        for a, b in zip(cuts, cuts[1:]):
            if b - a < 1e-6: continue
            if not any(a >= s - 1e-6 and b <= e + 1e-6 for s, e in iv): continue
            m = (a + b) / 2
            if o == 'h': i1, i2 = inside(m, c - 0.05), inside(m, c + 0.05)
            else: i1, i2 = inside(c - 0.05, m), inside(c + 0.05, m)
            ext = not (i1 and i2)
            out.append(dict(o=o, c=c, a=a, b=b, t=0.25 if ext else 0.15, ext=ext, pav=pav))
    # funde pedaços contíguos de mesmo tipo
    out.sort(key=lambda w: (w['o'], w['c'], w['a']))
    merged = []
    for w in out:
        if merged and merged[-1]['o'] == w['o'] and merged[-1]['c'] == w['c'] and abs(merged[-1]['b'] - w['a']) < 1e-6 and merged[-1]['t'] == w['t']:
            merged[-1]['b'] = w['b']
        else: merged.append(dict(w))
    return merged

def pip(x, y, pts):
    c = False
    for (x1, y1), (x2, y2) in zip(pts, pts[1:] + pts[:1]):
        if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1: c = not c
    return c

W = {'T': _walls('T'), 'S': _walls('S')}
# parapeito do terraço (S9) — mureta 1,10 m nas bordas externas
TERRACO_PARAPEITO = [('h', 20.0, 0.0, 6.8), ('v', 0.0, 13.0, 20.0)]

def wall_top(w):
    """altura da parede (topo) para o 3D e os cortes."""
    if w['pav'] == 'S': return LAJE_T + 3.00
    y = w['c'] if w['o'] == 'h' else (w['a'] + w['b']) / 2
    x = w['c'] if w['o'] == 'v' else (w['a'] + w['b']) / 2
    if 5 <= y <= 20 and x <= 12.8 + 1e-6: return LAJE_T
    if 20 < y < 23 and 6.7 <= x <= 8.3: return 3.40
    if w['o'] == 'h' and abs(w['c'] - 42.0) < 1e-6: return 6.40     # parede comum torra/galpão (o galpão sobe por cima)
    if 23 - 1e-6 <= y <= 42 + 1e-6:
        return 6.40 if w['ext'] else (6.00 if any(abs(x - v) < 1e-6 for v in ()) else 6.40)
    return GALPAO_BEIRAL

# ---------------------------------------------------------------- MOBILIÁRIO E EQUIPAMENTOS (não rebeneficiamento)
# key, nome, pav, x0,x1,y0,y1, z0,z1, tipo (cor/símbolo), n (nº na legenda)
F = []
def it(nome, pav, x0, x1, y0, y1, z0, z1, tipo, n=None, **kw):
    F.append(dict(nome=nome, pav=pav, x0=x0, x1=x1, y0=y0, y1=y1, z0=z0, z1=z1, tipo=tipo, n=n, **kw))
T, S = 'T', 'S'
# Hall
it('Balcão de recepção (secretária, computador)', T, 3.4, 5.8, 9.9, 10.7, 0, 1.05, 'balcao', 1)
it('Cadeira', T, 4.3, 4.85, 10.9, 11.45, 0, 0.9, 'cadeira')
it('Monitor', T, 4.35, 4.85, 10.15, 10.25, 1.05, 1.45, 'eq')
it('Painel de marca ORNATTO (madeira + letras em bronze)', T, 2.8, 2.9, 5.6, 9.6, 0.3, 3.0, 'painel', 2)
it('Sofá de espera (3 lugares)', T, 7.25, 8.05, 6.0, 8.2, 0, 0.8, 'sofa', 3)
it('Poltrona', T, 5.9, 6.6, 7.0, 7.7, 0, 0.8, 'sofa')
it('Poltrona', T, 5.9, 6.6, 7.9, 8.6, 0, 0.8, 'sofa')
it('Mesa de centro', T, 6.75, 7.15, 6.8, 7.8, 0, 0.4, 'mesa')
it('Expositor de produtos Ornatto', T, 2.9, 3.4, 11.2, 13.4, 0, 2.2, 'estante', 4)
it('Banqueta', T, 7.55, 7.9, 11.3, 11.65, 0, 0.75, 'cadeira')
it('Banqueta', T, 7.55, 7.9, 12.0, 12.35, 0, 0.75, 'cadeira')
it('Banqueta', T, 7.55, 7.9, 12.7, 13.05, 0, 0.75, 'cadeira')
# Café
it('Balcão de atendimento voltado ao hall', T, 8.25, 8.95, 11.0, 13.4, 0, 1.05, 'balcao', 5)
it('Bancada de trabalho (pia, máquina de espresso, moedores)', T, 12.15, 12.75, 10.8, 15.1, 0, 0.92, 'bancada', 6)
it('Máquina de espresso profissional', T, 12.2, 12.75, 11.2, 12.1, 0.92, 1.42, 'eq', 7)
it('Moedores (espresso e filtrado)', T, 12.3, 12.7, 12.25, 12.85, 0.92, 1.55, 'eq', 8)
it('Pia + filtro de água', T, 12.2, 12.75, 13.3, 14.0, 0.85, 0.92, 'pia')
it('Métodos filtrados e chaleiras', T, 8.3, 8.9, 12.5, 13.3, 1.05, 1.3, 'eq', 9)
it('Armários superiores', T, 12.4, 12.75, 10.8, 15.1, 1.6, 2.4, 'armario')
it('Geladeira sob bancada', T, 12.15, 12.75, 14.2, 14.8, 0, 0.85, 'eq')
# Escritório
it('Mesa principal + computador', T, 10.5, 12.3, 7.6, 8.4, 0, 0.75, 'mesa', 10)
it('Cadeira', T, 11.1, 11.7, 8.55, 9.15, 0, 1.0, 'cadeira')
it('Cadeira', T, 10.8, 11.3, 6.9, 7.4, 0, 0.9, 'cadeira')
it('Cadeira', T, 11.5, 12.0, 6.9, 7.4, 0, 0.9, 'cadeira')
it('Mesa de reunião / atendimento comercial (6 lugares)', T, 8.9, 9.9, 5.7, 7.9, 0, 0.75, 'mesa', 11)
for yy in (5.85, 6.55, 7.25):
    it('Cadeira', T, 8.4, 8.85, yy, yy + 0.45, 0, 0.9, 'cadeira'); it('Cadeira', T, 9.95, 10.4, yy, yy + 0.45, 0, 0.9, 'cadeira')
it('Armários e arquivos', T, 8.25, 8.75, 8.3, 10.5, 0, 2.1, 'armario', 12)
it('Aparador', T, 12.25, 12.75, 9.6, 10.5, 0, 0.8, 'armario')
# Prova
it('Mesa de prova (3,0 × 1,2 m, 8 provadores)', T, 1.9, 4.9, 17.6, 18.8, 0, 0.92, 'mesa', 13)
it('Bancada com moedores, balança e chaleiras', T, 2.7, 4.85, 13.65, 14.3, 0, 0.92, 'bancada', 14)
it('Pia + água filtrada (osmose)', T, 0.05, 0.7, 16.8, 18.0, 0, 0.92, 'pia', 15)
it('Bancada de apoio', T, 0.05, 0.7, 18.0, 19.9, 0, 0.92, 'bancada')
it('Armários de xícaras e utensílios', T, 6.15, 6.75, 18.3, 19.9, 0, 2.2, 'armario', 16)
it('Carrinho de amostras do dia', T, 5.6, 6.6, 14.4, 15.0, 0, 0.9, 'estante', 17)
it('Moedor', T, 2.9, 3.3, 13.75, 14.15, 0.92, 1.45, 'eq'); it('Moedor', T, 3.5, 3.9, 13.75, 14.15, 0.92, 1.45, 'eq')
# Amostras
it('Prateleiras de amostras verdes (por produtor/safra/processo)', T, 0.05, 0.5, 13.7, 16.5, 0, 2.2, 'estante', 18)
it('Prateleiras de amostras torradas (potes herméticos)', T, 0.6, 2.5, 13.65, 14.05, 0, 2.2, 'estante', 19)
it('Bancada de trabalho / etiquetagem', T, 1.95, 2.55, 14.3, 16.5, 0, 0.92, 'bancada', 20)
# WCs e copa
for y0 in (15.2, 17.6):
    it('Bacia', T, 9.6, 10.35, y0 + 0.2, y0 + 0.6, 0, 0.45, 'loucas'); it('Lavatório', T, 8.6, 9.2, y0 + 1.9, y0 + 2.35, 0.8, 0.85, 'loucas')
it('Bancada + pia + lava-louças', T, 12.15, 12.75, 15.4, 18.6, 0, 0.92, 'bancada')
it('Estoque de café e insumos do bar', T, 10.55, 11.0, 16.2, 19.8, 0, 2.2, 'estante')
it('Tanque e prateleiras', T, 0.1, 2.7, 12.9, 13.5, 0, 1.8, 'estante')
# Lab CQ
it('Bancada CQ (colorímetro, umidade, moedor de análise)', T, 0.05, 0.7, 23.3, 26.7, 0, 0.92, 'bancada', 21)
it('Torrador de amostras', T, 1.0, 2.0, 23.2, 23.9, 0, 1.4, 'torrador', 22)
it('Mesa de análise', T, 1.6, 3.2, 25.2, 26.2, 0, 0.9, 'mesa')
# Refeitório
it('Mesa (6 lugares)', T, 4.8, 6.4, 24.4, 25.4, 0, 0.75, 'mesa', 23)
it('Bancada copa (pia, micro-ondas, geladeira)', T, 3.45, 4.05, 23.3, 26.7, 0, 0.92, 'bancada')
# Torra
it('Envelope do torrador principal (opção até 60 kg/batelada — ver opções)', T, 0.4, 4.0, 30.6, 32.8, 0, 2.6, 'torrador', 24)
it('Carregador de café verde (vácuo) + balança', T, 4.3, 5.2, 30.6, 31.4, 0, 3.2, 'eq', 25)
it('Ciclone de película + chaminé (sai pela cobertura)', T, 4.3, 5.1, 32.0, 32.8, 0, 3.4, 'ciclone', 26)
it('Posição reservada para 2º torrador (ampliação)', T, 0.4, 4.0, 27.6, 29.8, 0, 0, 'reserva', 27)
it('Bancada de CQ da torra (sob o visor)', T, 6.15, 6.75, 30.2, 34.2, 0, 0.92, 'bancada', 28)
for i in range(3):
    for j in range(2):
        it('Palete de café verde (≈ 15 sc)', T, 0.25 + i * 1.15, 1.25 + i * 1.15, 33.9 + j * 1.45, 35.1 + j * 1.45, 0, 1.4, 'palete', 29 if i == 0 and j == 0 else None)
it('Tubulação de transporte a vácuo → silos de descanso', T, 3.8, 8.6, 31.4, 31.6, 2.9, 3.05, 'tubo')
# Descanso e moagem
for i in range(4):
    it('Silo de descanso c/ válvula desgaseificadora', T, 9.0 + i * 1.25, 10.0 + i * 1.25, 35.6, 36.7, 0, 2.6, 'silo', 30 if i == 0 else None)
it('Moedor industrial 1', T, 14.05, 14.85, 32.2, 33.1, 0, 1.7, 'eq', 31)
it('Moedor industrial 2 (ampliação)', T, 14.05, 14.85, 33.4, 34.3, 0, 1.7, 'eq')
it('Balança de plataforma', T, 9.0, 9.9, 32.3, 33.2, 0, 0.1, 'eq', 32)
# Envase
it('Dosadora / pesadora semiautomática (grãos e moído)', T, 13.55, 14.8, 28.9, 31.5, 0, 2.3, 'eq', 33)
it('Seladora contínua + codificador de lote e validade', T, 10.6, 13.4, 30.75, 31.45, 0, 1.2, 'eq', 34)
it('Balança de conferência (checkweigher)', T, 9.6, 10.5, 30.6, 31.45, 0, 1.0, 'eq', 35)
it('Mesa de rotulagem e encaixotamento', T, 9.4, 12.6, 27.5, 28.5, 0, 0.9, 'mesa', 36)
it('Seladora a vácuo / embalagens especiais e kits', T, 13.6, 14.8, 26.9, 28.1, 0, 1.0, 'eq', 37)
# Estoque acabado
it('Estantes de produto acabado', T, 8.35, 12.8, 23.1, 23.6, 0, 2.2, 'estante', 38)
it('Estantes de produto acabado', T, 14.3, 14.85, 24.9, 26.5, 0, 2.2, 'estante')
it('Mesa de conferência e expedição', T, 9.2, 11.2, 24.6, 25.6, 0, 0.9, 'mesa', 39)
it('Insumos de embalagem (bags com válvula, rótulos, caixas)', T, 8.35, 8.85, 25.6, 26.5, 0, 2.2, 'estante', 40)
# Sala técnica e vestiários
it('QGBT + CCM da linha (CLP, inversores)', T, 0.2, 2.8, 37.15, 37.75, 0, 2.1, 'painel_el', 41)
it('Compressor de parafuso (ar da Satake)', T, 3.2, 4.6, 37.3, 38.4, 0, 1.4, 'eq', 42)
it('Secador de ar + filtros', T, 3.6, 4.6, 38.8, 39.5, 0, 1.3, 'eq')
it('Reservatório de ar', T, 3.7, 4.5, 40.0, 40.8, 0, 1.8, 'silo')
for y0, nm in ((37.0, 'M'), (39.5, 'F')):
    it('Chuveiro', T, 13.75, 14.85, y0 + 0.1, y0 + 1.1, 0, 0.05, 'box')
    it('Chuveiro', T, 12.55, 13.65, y0 + 0.1, y0 + 1.1, 0, 0.05, 'box')
    it('Bacia', T, 14.2, 14.85, y0 + 1.5, y0 + 2.2, 0, 0.45, 'loucas')
    it('Bancada lavatórios', T, 9.6, 12.2, y0 + 0.05, y0 + 0.6, 0.8, 0.9, 'bancada')
    it('Armários individuais', T, 8.9, 12.3, y0 + 1.95, y0 + 2.45, 0, 1.9, 'armario', 43 if nm == 'M' else None)
    it('Banco', T, 9.6, 12.0, y0 + 1.2, y0 + 1.55, 0, 0.45, 'mesa')
# Residência
it('Sofá', S, 3.0, 5.2, 6.0, 6.9, LAJE_T, LAJE_T + 0.8, 'sofa', 44)
it('Mesa de jantar (4)', S, 5.8, 7.4, 8.2, 9.2, LAJE_T, LAJE_T + 0.75, 'mesa')
it('Cozinha compacta (bancada, cooktop, geladeira)', S, 2.85, 3.5, 8.0, 11.5, LAJE_T, LAJE_T + 0.92, 'bancada', 45)
it('Rack / TV', S, 3.0, 5.2, 9.9, 10.3, LAJE_T, LAJE_T + 0.5, 'armario')
it('Cama casal 1,58 × 1,98', S, 9.4, 11.4, 5.6, 7.6, LAJE_T, LAJE_T + 0.5, 'cama', 46)
it('Guarda-roupa', S, 8.25, 8.85, 7.8, 11.4, LAJE_T, LAJE_T + 2.4, 'armario')
it('Cama casal 1,58 × 1,98', S, 10.6, 12.6, 16.6, 18.6, LAJE_T, LAJE_T + 0.5, 'cama')
it('Guarda-roupa', S, 9.2, 12.6, 13.1, 13.7, LAJE_T, LAJE_T + 2.4, 'armario')
it('Mesa de trabalho', S, 7.0, 8.4, 19.2, 19.9, LAJE_T, LAJE_T + 0.75, 'mesa')
for (x0, y0) in ((10.7, 9.5), (6.9, 13.1)):
    it('Bacia', S, x0 + 1.4, x0 + 2.05, y0 + 0.1, y0 + 0.5, LAJE_T, LAJE_T + 0.45, 'loucas')
    it('Box', S, x0 + 0.05, x0 + 1.0, y0 + 0.05, y0 + 1.0, LAJE_T, LAJE_T + 0.05, 'box')
it('Tanque + máquina de lavar', S, 0.1, 2.7, 12.4, 12.95, LAJE_T, LAJE_T + 0.9, 'bancada')
it('Mesa externa (6)', S, 2.0, 4.6, 16.2, 17.2, LAJE_T, LAJE_T + 0.75, 'mesa')
it('Floreira', S, 0.1, 6.7, 19.4, 19.9, LAJE_T, LAJE_T + 0.6, 'jardim')
# remove entradas None geradas acima
F[:] = [f for f in F if f]

# ---------------------------------------------------------------- ESCADA PRIVATIVA (em U)
ESCADA = dict(x0=0.0, x1=2.8, y0=5.0, y1=10.2, h=LAJE_T, n=22)   # 22 espelhos de 17,3 cm; pisos de 28 cm
ESC_L1 = (0.12, 1.32)   # lance 1 (sobe em direção ao fundo)
ESC_L2 = (1.48, 2.68)   # lance 2 (volta para a frente)
ESC_Y = (6.2, 9.0)      # trecho dos degraus (10 pisos × 0,28)
ESC_PATAMAR = (9.0, 10.08)

# =================================================================== LINHA DE REBENEFICIAMENTO (mesmas máquinas da Etapa 2)
# Envelopes de máquina = premissas (substituir pela plaqueta / catálogo). Linha ao longo da parede oeste do galpão,
# fluxo dos fundos (Rua B, recebimento) para a frente (transferência para a torra).
ENV = {
    'catador':  dict(dl=2.2, dw=1.4, dz=2.6, ent=1.9, sai=0.7),
    'classif':  dict(dl=3.0, dw=1.6, dz=1.8, ent=1.4, sai=0.6),
    'densim':   dict(dl=3.2, dw=1.9, dz=2.2, ent=1.9, sai=0.8),
    'satake':   dict(dl=1.7, dw=1.5, dz=2.4, ent=2.3, sai=0.6),
}
MO = {
    'M1': moega('Moega 1 — Recebimento', 30, 2.00, 0.25, 45.0, 'Recebe big bag/sacaria pela grade a +1,00 m; alimenta o E1.'),
    'M2': moega('Moega 2 — Entrada da densimétrica', 20, 1.40, 0.25, 37.5, 'Pulmão da fração escolhida, sobre a entrada da mesa.'),
    'M3': moega('Moega 3 — Repasse da densimétrica (pulmão)', 25, 1.80, 0.25, 30.0, 'Pulmão principal antes da Satake, rebaixada em poço; alimenta o E3.'),
    'M4': moega('Moega 4 — Entrada da Satake', 6, 1.20, 0.25, 30.0, 'Carga da Satake com sensor de nível comandando o E3.'),
    'M5A': moega('Moega 5A — Repasse da eletrônica (aceito)', 10, 1.50, 0.25, 27.9, 'Café aprovado; ensaque com balança embutida.'),
    'M5B': moega('Moega 5B — Repasse da eletrônica (rejeito)', 6, 1.00, 0.25, 2.1, 'Rejeito separado; ensaque ou repasse em campanha.'),
}
NECK, COL = 0.21, 0.10
XL = 3.3
ANG_BICA = 45.0          # inclinação mínima adotada para bicas de café verde (escoamento por gravidade)
def drop(h): return h * math.tan(math.radians(ANG_BICA)) + 0.05
Z = {}
# --- recebimento: M1 rasa e larga para reduzir o poço do E1
Z['M1_top'] = 1.00
Z['M1_tip'] = Z['M1_top'] - COL - MO['M1']['H']
P_M1 = (XL, 61.4); P_E1 = (XL, 59.65)
Z['E1_in'] = Z['M1_tip'] - NECK - drop(0.95)            # saída excêntrica da M1 → pé do E1
Z['pit_E1'] = Z['E1_in'] - 0.50
# --- catador sobre plataforma (+2,00) e classificadora
Z['catador_base'] = 2.00
Z['cat_in'] = Z['catador_base'] + ENV['catador']['ent']; Z['cat_out'] = Z['catador_base'] + ENV['catador']['sai']
Z['E1_desc'] = Z['cat_in'] + drop(0.55)
Z['classif_base'] = 0.60
Z['cla_in'] = Z['classif_base'] + ENV['classif']['ent']; Z['cla_out'] = Z['classif_base'] + ENV['classif']['sai']
Z['E2_in'] = Z['cla_out'] - drop(0.40)
Z['pit_E2'] = max(0.0, Z['E2_in'] - 0.50) if Z['E2_in'] - 0.5 > 0 else Z['E2_in'] - 0.50
# --- densimétrica com M2 em cima
Z['densim_base'] = 0.60
Z['M2_tip'] = Z['densim_base'] + ENV['densim']['ent'] + 0.04 + NECK
Z['M2_top'] = Z['M2_tip'] + MO['M2']['H'] + COL
Z['E2_desc'] = Z['M2_top'] + drop(0.40)
Z['den_out'] = Z['densim_base'] + ENV['densim']['sai']
Z['M3_top'] = Z['den_out'] - drop(0.20)
Z['M3_tip'] = Z['M3_top'] - COL - MO['M3']['H']
Z['E3_in'] = Z['M3_tip'] - NECK - drop(0.88)
Z['pit_E3'] = Z['E3_in'] - 0.50
# --- Satake sobre plataforma (+2,40)
Z['sat_base'] = 2.40
Z['sat_ent'] = Z['sat_base'] + ENV['satake']['ent']
Z['sat_sai'] = Z['sat_base'] + ENV['satake']['sai']
Z['M4_tip'] = Z['sat_ent'] + NECK
Z['M4_top'] = Z['M4_tip'] + MO['M4']['H'] + COL
Z['E3_desc'] = Z['M4_top'] + drop(0.90)
Z['M5A_top'] = Z['sat_sai'] - drop(0.70)
Z['M5A_tip'] = Z['M5A_top'] - COL - MO['M5A']['H']
Z['M5B_top'] = Z['sat_sai'] - drop(0.94)
Z['M5B_tip'] = Z['M5B_top'] - COL - MO['M5B']['H']
Z['bocal'] = Z['M5A_tip'] - NECK
HEAD = 0.55
Z['E1_top'] = Z['E1_desc'] + HEAD; Z['E2_top'] = Z['E2_desc'] + HEAD; Z['E3_top'] = Z['E3_desc'] + HEAD

E = []   # elementos da linha (x0,x1,y0,y1,z0,z1)
def add(key, nome, tipo, x0, x1, y0, y1, z0, z1, **kw):
    E.append(dict(key=key, nome=nome, tipo=tipo, x0=x0, x1=x1, y0=y0, y1=y1, z0=z0, z1=z1, **kw))
def mach(key, nome, env, y_out, base, xc=XL):
    e = ENV[env]
    add(key, nome, 'maquina', xc - e['dw'] / 2, xc + e['dw'] / 2, y_out, y_out + e['dl'], base, base + e['dz'])
def hop(key, mk, xc, yc, tip):
    m = MO[mk]; L = m['L']
    add(key, m['nome'], 'moega', xc - L / 2, xc + L / 2, yc - L / 2, yc + L / 2, tip - NECK, tip + m['H'] + COL, moega=mk, tip=tip, Hc=m['Hc'], Hp=m['Hp'], L=L, d=m['d'])
def elev(key, nome, xc, yc, zb, zt):
    add(key, nome, 'elevador', xc - 0.45, xc + 0.45, yc - 0.3, yc + 0.3, zb, zt)
def plat(key, nome, x0, x1, y0, y1, h):
    add(key, nome, 'plataforma', x0, x1, y0, y1, h - 0.15, h)

hop('M1', 'M1', *P_M1, Z['M1_tip'])
add('portico', 'Pórtico de big bag', 'portico', 2.1, 4.5, 60.3, 62.7, 0, 4.6)
elev('E1', 'Elevador E1', *P_E1, Z['pit_E1'], Z['E1_top'])
plat('Pc', 'Plataforma do catador (+2,00)', 1.9, 4.7, 56.6, 59.3, Z['catador_base'])
mach('catador', 'Catador de pedras Pinhalense', 'catador', 56.8, Z['catador_base'])
mach('classif', 'Classificadora de peneiras Pinhalense', 'classif', 53.6, Z['classif_base'])
add('est_fr', 'Ensaque das frações de peneira', 'ensaque', 0.35, 1.55, 53.6, 56.6, 0, 1.0)
elev('E2', 'Elevador E2', XL, 53.1, Z['pit_E2'], Z['E2_top'])
mach('densim', 'Mesa densimétrica Pinhalense', 'densim', 49.4, Z['densim_base'])
hop('M2', 'M2', XL, 51.7, Z['M2_tip'])
add('est_sub', 'Ensaque de leves e médios', 'ensaque', 0.35, 1.55, 49.4, 52.6, 0, 1.0)
hop('M3', 'M3', XL, 48.5, Z['M3_tip'])
elev('E3', 'Elevador E3', 4.75, 47.1, Z['pit_E3'], Z['E3_top'])
plat('Ps', 'Plataforma da Satake (+2,40)', 2.2, 5.1, 43.4, 46.3, Z['sat_base'])
add('satake', 'Selecionadora eletrônica Satake', 'maquina', 3.0, 4.5, 44.3, 46.0, Z['sat_base'], Z['sat_base'] + ENV['satake']['dz'])
hop('M4', 'M4', 3.75, 45.4, Z['M4_tip'])
hop('M5A', 'M5A', 1.55, 44.45, Z['M5A_tip'])
hop('M5B', 'M5B', 1.7, 46.6, Z['M5B_tip'])
add('ens', 'Ensaque aceito/rejeito (balança embutida)', 'ensaque', 0.6, 2.5, 43.5, 47.2, 0, 1.0)
add('filtro', 'Filtro de mangas + exaustor (externo)', 'tecnico', 0.4, 2.6, 63.6, 66.0, 0, 5.2)
add('dutos', 'Dutos de aspiração (no alto, parede oeste)', 'duto', 0.15, 0.45, 43.0, 63.0, 6.4, 6.7)

NUM = {'M1': 1, 'portico': 2, 'E1': 3, 'Pc': 4, 'catador': 5, 'classif': 6, 'est_fr': 7, 'E2': 8, 'densim': 9, 'M2': 10,
       'est_sub': 11, 'M3': 12, 'E3': 13, 'Ps': 14, 'satake': 15, 'M4': 16, 'M5A': 17, 'M5B': 18, 'ens': 19, 'filtro': 20}

# transferências por gravidade (bicas): origem → destino, com verificação de inclinação
BICAS = [
    ('M1 → pé do E1', (XL, 60.9, Z['M1_tip'] - NECK), (XL, 59.95, Z['E1_in'])),
    ('E1 → catador', (XL, 59.35, Z['E1_desc']), (XL, 58.8, Z['cat_in'])),
    ('catador → classificadora', (XL, 57.0, Z['cat_out']), (XL, 56.4, Z['cla_in'])),
    ('classificadora → pé do E2', (XL, 53.8, Z['cla_out']), (XL, 53.4, Z['E2_in'])),
    ('E2 → Moega 2', (XL, 52.8, Z['E2_desc']), (XL, 52.4, Z['M2_top'])),
    ('densimétrica → Moega 3', (XL, 49.6, Z['den_out']), (XL, 49.4, Z['M3_top'])),
    ('M3 → pé do E3', (3.9, 48.0, Z['M3_tip'] - NECK), (4.5, 47.35, Z['E3_in'])),
    ('E3 → Moega 4', (4.75, 46.8, Z['E3_desc']), (4.35, 46.0, Z['M4_top'])),
    ('Satake (aceito) → M5A', (3.0, 44.4, Z['sat_sai']), (2.3, 44.4, Z['M5A_top'])),
    ('Satake (rejeito) → M5B', (3.0, 45.6, Z['sat_sai']), (2.2, 46.1, Z['M5B_top'])),
]
def bica_info():
    out = []
    for nome, a, b in BICAS:
        h = math.hypot(b[0] - a[0], b[1] - a[1]); dz = a[2] - b[2]
        out.append(dict(nome=nome, h=h, dz=dz, ang=math.degrees(math.atan2(dz, h)), L=math.dist(a, b)))
    return out
# estoque em paletes (1,2 × 1,0 m; 40 sc/palete empilhado ~2 m) — corredor x 5,4–8,4
ZONAS = [('aprovado', 'Café aprovado (pronto)', 43.2, 48.4), ('fracoes', 'Frações aguardando', 48.9, 53.4), ('bruto', 'Café bruto (recebido)', 53.9, 60.6)]
PAL = []
for k, nome, ya, yb in ZONAS:
    n = int((yb - ya + 0.05) // 1.1)
    for i in range(n):
        for j in range(4):
            x0 = 8.9 + j * 1.45; y0 = ya + i * 1.1
            PAL.append(dict(zona=k, x0=x0, x1=x0 + 1.2, y0=y0, y1=y0 + 1.0))
SACAS_PALETE = 40
CAP_ZONA = {k: sum(1 for p in PAL if p['zona'] == k) for k, _, _, _ in ZONAS}
CORREDOR_G = (5.4, 8.4)
DESCARGA = (5.2, 10.2, 60.8, 62.8)   # área livre de descarga junto ao portão

# =================================================================== ÁREA EXTERNA
EXT = []
def ex(nome, x0, x1, y0, y1, tipo, z1=0.0, **kw):
    EXT.append(dict(nome=nome, x0=x0, x1=x1, y0=y0, y1=y1, tipo=tipo, z1=z1, **kw))
ex('Jardim / acesso da residência', 0.0, 2.8, 0.0, 5.0, 'jardim')
ex('Praça de acesso (piso drenante)', 2.8, 6.6, 0.0, 5.0, 'piso')
ex('Vaga PNE (+ faixa 1,20)', 6.6, 10.3, 0.0, 5.0, 'vaga', pne=True)
ex('Vaga visitante / carga leve', 10.3, 12.8, 0.0, 5.0, 'vaga')
ex('Passagem de serviço (descoberta)', 12.8, 15.0, 0.0, 23.0, 'servico')
ex('Jardim do pátio (luz da sala de prova)', 0.0, 6.8, 20.0, 23.0, 'jardim')
ex('Jardim do pátio', 8.2, 12.8, 20.0, 23.0, 'jardim')
ex('Pátio de carga e descarga (piso intertravado)', 2.8, 15.0, 63.0, 72.0, 'patio')
ex('Faixa técnica', 0.0, 2.8, 63.0, 72.0, 'tecnica')
ex('Vaga funcionários', 10.0, 12.5, 64.0, 69.0, 'vaga')
ex('Vaga funcionários', 12.5, 15.0, 64.0, 69.0, 'vaga')
ex('Central de GLP (abrigo ventilado — posição a validar NBR 13523)', 0.3, 2.6, 69.2, 71.7, 'glp', z1=2.2)
PORTOES = [dict(nome='Portão de serviço (correr) 2,2 m', y=0.0, a0=12.8, a1=15.0),
           dict(nome='Portão de correr 10 m (caminhões)', y=72.0, a0=3.0, a1=13.0),
           dict(nome='Portão de pedestres (funcionários)', y=72.0, a0=13.4, a1=14.6)]
MUROS = [('v', 0.0, 0.0, 5.0), ('v', 15.0, 0.0, 23.0), ('v', 0.0, 20.0, 23.0), ('v', 0.0, 63.0, 72.0), ('v', 15.0, 63.0, 72.0)]

# =================================================================== QUADRO DE ÁREAS
def quadro():
    q = {}
    for pav in ('T', 'S'):
        q[pav] = sum(r['area'] for r in R if r['pav'] == pav and r['id'] != 'S9')
    proj = sum((b['x1'] - b['x0']) * (b['y1'] - b['y0']) for b in BLOCOS if b['k'] != 'torre')
    q['projecao'] = proj
    q['terraco'] = RM['S9']['area']
    q['marquise'] = (MARQUISE['x1'] - MARQUISE['x0']) * (MARQUISE['y1'] - MARQUISE['y0'])
    q['terreno'] = LOTE['W'] * LOTE['L']
    q['TO'] = proj / q['terreno']
    q['CA'] = (q['T'] + q['S']) / q['terreno']
    jard = sum((e['x1'] - e['x0']) * (e['y1'] - e['y0']) for e in EXT if e['tipo'] == 'jardim')
    q['permeavel_jardim'] = jard
    q['permeavel_drenante'] = (6.6 - 2.8) * 5 + (12.8 - 6.6) * 5 * 0.5   # praça + vagas em concregrama (50 %)
    q['por_setor'] = {}
    for r in R:
        if r['id'] == 'S9': continue
        k = r['setor'] if r['pav'] == 'T' else 'resid'
        q['por_setor'][k] = q['por_setor'].get(k, 0) + r['area']
    return q

if __name__ == '__main__':
    for r in R: print(r['id'], r['nome'], round(r['area'], 2))
    q = quadro(); print({k: (round(v, 2) if isinstance(v, float) else v) for k, v in q.items()})
    print(len(W['T']), 'paredes T', len(W['S']), 'paredes S', len(F), 'itens')
    for k, v in Z.items(): print(f'{k:10s} {v:6.2f}')
    print(CAP_ZONA)
