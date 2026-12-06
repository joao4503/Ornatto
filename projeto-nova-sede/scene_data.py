"""Exporta o modelo como lista de primitivas 3D (caixas, cilindros, moegas, imagens) — o three.js só desenha o que sai daqui."""
import json, base64
from model import *

B = []   # [x0,x1,y0,y1,z0,z1,mat,layer]
def box(x0, x1, y0, y1, z0, z1, mat, layer):
    if x1 - x0 > 1e-4 and y1 - y0 > 1e-4 and z1 - z0 > 1e-4:
        B.append([round(x0, 3), round(x1, 3), round(y0, 3), round(y1, 3), round(z0, 3), round(z1, 3), mat, layer])
CYL = []  # [cx,cy,r,z0,z1,mat,layer]
SPEC = [] # moegas e imagens

def wall_top3(w):
    if w['pav'] == 'S': return 7.60 if w['ext'] else LAJE_T + 3.0 - 0.22
    y = w['c'] if w['o'] == 'h' else (w['a'] + w['b']) / 2
    x = w['c'] if w['o'] == 'v' else (w['a'] + w['b']) / 2
    if w['o'] == 'h' and abs(w['c'] - 42.0) < 1e-6: return 10.5
    if 5 <= y <= 20 + 1e-6 and x <= 12.8 + 1e-6 and not (w['o'] == 'h' and abs(w['c'] - 20) < 1e-6 and 6.8 <= x <= 8.2):
        return LAJE_T - 0.25
    if 20 < y < 23 + 1e-6 and 6.7 <= x <= 8.3 and w['o'] == 'v': return 3.20
    if 23 - 1e-6 <= y <= 42 + 1e-6: return 7.0 if w['ext'] else 6.05
    return 10.5

def wall_mat(w, z0, z1):
    y = w['c'] if w['o'] == 'h' else (w['a'] + w['b']) / 2
    if y >= 42 - 1e-6 and w['ext']: return 'galpao_ext'
    if w['pav'] == 'S' and w['ext']: return 'verde'
    if w['ext'] and 23 <= y <= 42: return 'concreto'
    if w['ext']: return 'concreto_claro'
    return 'parede'

GLASS_T = ('janela', 'pele', 'alta', 'balcao')
def split_walls(ws):
    out = []
    cuts = [5.0, 20.0, 23.0, 42.0, 63.0]
    for w in ws:
        if w['o'] != 'v': out.append(w); continue
        pts = [w['a']] + [c for c in cuts if w['a'] + 1e-6 < c < w['b'] - 1e-6] + [w['b']]
        for a, b in zip(pts, pts[1:]):
            w2 = dict(w); w2['a'], w2['b'] = a, b; out.append(w2)
    return out
for pav in ('T', 'S'):
    zb = LAJE_T if pav == 'S' else 0.0
    for w in split_walls(W[pav]):
        top = wall_top3(w); t = w['t']
        ops = sorted([o for o in O if o['pav'] == pav and o['o'] == w['o'] and abs(o['c'] - w['c']) < 1e-6 and o['a1'] > w['a'] + 1e-6 and o['a0'] < w['b'] - 1e-6], key=lambda o: o['a0'])
        cur = w['a'] - (t / 2 if w['ext'] and w['o'] == 'h' else 0)
        end = w['b'] + (t / 2 if w['ext'] and w['o'] == 'h' else 0)
        segs = []
        for o in ops:
            if o['a0'] > cur: segs.append((cur, o['a0'], zb, top, None))
            segs.append((o['a0'], o['a1'], zb, top, o)); cur = o['a1']
        if cur < end: segs.append((cur, end, zb, top, None))
        lay = 'w' + pav
        for a, b, z0, z1, o in segs:
            def put(za, zc, mat):
                if w['o'] == 'h': box(a, b, w['c'] - t / 2, w['c'] + t / 2, za, zc, mat, lay)
                else: box(w['c'] - t / 2, w['c'] + t / 2, a, b, za, zc, mat, lay)
            if o is None:
                put(z0, z1, wall_mat(w, z0, z1))
                if pav == 'S' and w['ext']:
                    # revestimento interno claro do lado do ambiente
                    m_ = (a + b) / 2
                    for sgn in (-1, 1):
                        px, py = (m_, w['c'] + sgn * 0.3) if w['o'] == 'h' else (w['c'] + sgn * 0.3, m_)
                        if any(r['pav'] == 'S' and r['id'] != 'S9' and pip(px, py, r['pts']) for r in R):
                            off = sgn * (t / 2 + 0.006)
                            if w['o'] == 'h': box(a, b, w['c'] + off - 0.005, w['c'] + off + 0.005, z0, LAJE_T + 2.78, 'parede', lay)
                            else: box(w['c'] + off - 0.005, w['c'] + off + 0.005, a, b, z0, LAJE_T + 2.78, 'parede', lay)
                continue
            if o['sill'] > 0: put(z0, zb + o['sill'], wall_mat(w, z0, z1))
            if zb + o['head'] < z1: put(zb + o['head'], z1, wall_mat(w, z0, z1))
            # vidro / folha
            gt = 0.03
            def pane(za, zc, mat, lay2):
                if w['o'] == 'h': box(a, b, w['c'] - gt, w['c'] + gt, za, zc, mat, lay2)
                else: box(w['c'] - gt, w['c'] + gt, a, b, za, zc, mat, lay2)
            if o['tipo'] in GLASS_T and o['tipo'] != 'balcao':
                pane(zb + o['sill'], zb + o['head'], 'vidro', 'glass' + pav)
                # caixilhos
                n = max(1, round((o['a1'] - o['a0']) / 1.2))
                for i in range(n + 1):
                    u = o['a0'] + i * (o['a1'] - o['a0']) / n
                    if w['o'] == 'h': box(u - 0.025, u + 0.025, w['c'] - 0.05, w['c'] + 0.05, zb + o['sill'], zb + o['head'], 'caixilho', 'glass' + pav)
                    else: box(w['c'] - 0.05, w['c'] + 0.05, u - 0.025, u + 0.025, zb + o['sill'], zb + o['head'], 'caixilho', 'glass' + pav)
            elif o['tipo'] == 'balcao':
                pass
            elif o['tipo'] in ('vidro',) and w['ext']:
                pane(zb, zb + o['head'], 'vidro', 'glass' + pav)
            elif o['tipo'] in ('porta', 'cf', 'correr') and w['ext'] and o['c'] not in (63.0,):
                pane(zb, zb + o['head'], 'madeira_escura' if o['tipo'] != 'correr' else 'vidro', 'glass' + pav)

# pisos
for r in R:
    zb = LAJE_T if r['pav'] == 'S' else 0
    x0, x1, y0, y1 = bbox(r['pts'])
    mat = {'25': 'piso_ind', '15': 'piso_epoxi', '16': 'piso_epoxi', '17': 'piso_epoxi', '18': 'piso_epoxi', '19': 'piso_epoxi', '13': 'piso_epoxi',
           '20': 'piso_ind', '21': 'piso_ind', 'S9': 'deck'}.get(r['id'], 'piso_madeira' if r['pav'] == 'S' and r['setor'] == 'resid' and r['id'] not in ('S4', 'S8', 'S6', 'S1') else 'piso')
    # pisos de polígonos: decompõe em retângulos pela grade das coordenadas
    xs = sorted(set(p[0] for p in r['pts'])); ys = sorted(set(p[1] for p in r['pts']))
    for a, b in zip(xs, xs[1:]):
        for c_, d in zip(ys, ys[1:]):
            if pip((a + b) / 2, (c_ + d) / 2, r['pts']):
                box(a, b, c_, d, zb - 0.02 if r['pav'] == 'T' else zb - 0.01, zb + 0.01, mat, 'floor' + r['pav'])
                if r['pav'] == 'T' and r['h'] < 3.5 and r['id'] not in ('12',):
                    box(a, b, c_, d, r['h'], r['h'] + 0.03, 'forro', 'ceil')
# lajes e coberturas
box(2.8, 12.8, 5.0, 20.0, LAJE_T - 0.25, LAJE_T, 'laje', 'slab1')
box(0.0, 2.8, 10.2, 20.0, LAJE_T - 0.25, LAJE_T, 'laje', 'slab1')
box(0.0, 2.8, 5.0, 10.2, LAJE_T - 0.25, LAJE_T, 'laje_vazio', 'none')
box(2.8, 12.8, 5.0, 13.0, 6.58, 6.80, 'laje', 'roofS'); box(6.8, 12.8, 13.0, 20.0, 6.58, 6.80, 'laje', 'roofS'); box(0.0, 2.8, 10.2, 13.0, 6.58, 6.80, 'laje', 'roofS')
box(0.0, 2.8, 5.0, 10.2, 8.20, 8.40, 'verde', 'roofS')
for k in range(9):
    yy = 13.2 + k * 0.85
    box(0.05, 6.75, yy, yy + 0.08, 6.45, 6.62, 'madeira', 'roofS')
for xx in (0.1, 3.4, 6.65):
    box(xx, xx + 0.12, 13.0, 20.0, 6.62, 6.72, 'madeira', 'roofS')
box(0.0, 0.15, 13.0, 20.0, LAJE_T, LAJE_T + 1.1, 'verde', 'wS'); box(0.0, 6.8, 19.85, 20.0, LAJE_T, LAJE_T + 1.1, 'verde', 'wS')
box(6.8, 8.2, 20.0, 23.0, 3.20, 3.40, 'laje', 'roofL')
box(0.0, 15.0, 23.0, 42.0, 6.05, 6.40, 'telha', 'roofT')
# torre (marco da fachada) acima da laje
box(0.0, 2.8, 5.0, 10.2, 6.80, 8.60, 'verde', 'tower')
box(0.0, 2.8, 5.0, 5.25, 3.80, 6.80, 'verde', 'wS')
# galpão: pilares, tesouras e telhado
for k in range(5):
    yy = 42.0 + k * 21 / 4
    y0, y1 = max(42.15, yy - 0.15), min(62.85, yy + 0.15)
    for xx in (0.25, 14.45):
        box(xx, xx + 0.3, y0, y1, 0, GALPAO_BEIRAL, 'aco', 'roofG')
    box(0.25, 14.75, y0 + 0.05, y1 - 0.05, GALPAO_LIVRE - 0.05, GALPAO_LIVRE + 0.05, 'aco', 'roofG')
    for i in range(11):
        xx = 0.25 + i * 14.5 / 10
        ztop = GALPAO_BEIRAL + 0.4 * (1 - abs(xx - 7.5) / 7.25)
        box(xx - 0.03, xx + 0.03, y0 + 0.08, y1 - 0.08, GALPAO_LIVRE + 0.05, ztop, 'aco', 'roofG')
box(0.0, 15.0, 42.0, 63.0, 9.75, 9.95, 'telha_g', 'roofG')
# marquise e chaminé
box(MARQUISE['x0'], MARQUISE['x1'], MARQUISE['y0'], MARQUISE['y1'], MARQUISE['z'], MARQUISE['z'] + 0.3, 'verde_esc', 'ext')
CYL.append([4.7, 32.4, 0.2, 3.4, 11.0, 'inox', 'ext'])
# fachada principal: marquise de entrada, brises, símbolo, logotipo
box(2.8, 8.4, 3.6, 5.0, 3.30, 3.70, 'madeira', 'ext')
for i in range(17):
    xx = 3.1 + i * 0.235
    box(xx, xx + 0.07, 4.72, 4.86, LAJE_T + 0.05, LAJE_T + 2.85, 'madeira', 'ext')
SPEC.append(dict(t='img', src='symbol', x0=0.4, x1=2.4, y=4.86, z0=4.4, z1=7.6, face='-y'))
SPEC.append(dict(t='img', src='wordmark', x0=7.3, x1=12.3, y=4.86, z0=LAJE_T + 0.55, z1=LAJE_T + 2.75, face='-y'))
SPEC.append(dict(t='img', src='wordmark', x0=5.4, x1=10.0, y=63.14, z0=6.25, z1=8.45, face='+y'))
SPEC.append(dict(t='img', src='wordmark_dark', x0=2.95, x1=2.97, y0=5.8, y1=9.4, z0=0.9, z1=2.5, face='+x'))   # painel de marca do hall
# mobiliário e equipamentos
MATF = {'balcao': 'madeira', 'bancada': 'bancada', 'mesa': 'madeira_clara', 'cadeira': 'estofado', 'sofa': 'estofado2', 'armario': 'marcenaria',
        'estante': 'estante', 'eq': 'equip', 'pia': 'inox', 'loucas': 'louca', 'painel': 'madeira', 'torrador': 'torrador', 'palete': 'saca',
        'painel_el': 'painel_el', 'box': 'vidro', 'cama': 'cama', 'jardim': 'verde_planta'}
for it_ in F:
    tp = it_['tipo']
    if tp in ('reserva',):
        box(it_['x0'], it_['x1'], it_['y0'], it_['y1'], 0.0, 0.012, 'faixa', 'furnT'); continue
    lay = 'furn' + it_['pav']
    if tp in ('silo', 'ciclone'):
        CYL.append([(it_['x0'] + it_['x1']) / 2, (it_['y0'] + it_['y1']) / 2, min(it_['x1'] - it_['x0'], it_['y1'] - it_['y0']) / 2, it_['z0'], it_['z1'], 'inox', lay]); continue
    if tp == 'tubo':
        box(it_['x0'], it_['x1'], it_['y0'], it_['y1'], it_['z0'], it_['z1'], 'inox', lay); continue
    z1 = max(it_['z1'], it_['z0'] + 0.03)
    x0, x1, y0, y1, z0 = it_['x0'], it_['x1'], it_['y0'], it_['y1'], it_['z0']
    if tp == 'mesa' and z1 - z0 > 0.3:
        box(x0, x1, y0, y1, z1 - 0.05, z1, MATF[tp], lay)
        for (a, b) in ((x0 + 0.05, y0 + 0.05), (x1 - 0.1, y0 + 0.05), (x0 + 0.05, y1 - 0.1), (x1 - 0.1, y1 - 0.1)):
            box(a, a + 0.05, b, b + 0.05, z0, z1 - 0.05, 'aco', lay)
        continue
    if tp == 'cadeira':
        box(x0, x1, y0, y1, z0, z0 + 0.46, MATF[tp], lay); continue
    if tp == 'sofa':
        box(x0, x1, y0, y1, z0, z0 + 0.42, MATF[tp], lay)
        if x1 - x0 < y1 - y0:   # encosto no lado longo junto à parede mais próxima
            if x1 > 7.0: box(x1 - 0.18, x1, y0, y1, z0, z0 + 0.85, MATF[tp], lay)
            else: box(x0, x0 + 0.18, y0, y1, z0, z0 + 0.85, MATF[tp], lay)
        else:
            box(x0, x1, y0, y0 + 0.18, z0, z0 + 0.85, MATF[tp], lay)
        continue
    box(x0, x1, y0, y1, z0, z1, MATF.get(tp, 'equip'), lay)
    if tp == 'torrador':
        CYL.append([(it_['x0'] + it_['x1']) / 2 - 0.5, (it_['y0'] + it_['y1']) / 2, 0.55, it_['z1'], it_['z1'] + 0.2, 'inox', lay])
    if tp == 'cadeira' and it_['z1'] > 0.8:
        pass
# linha de rebeneficiamento
for e in E:
    t = e['tipo']
    if t == 'moega':
        SPEC.append(dict(t='moega', x=(e['x0'] + e['x1']) / 2, y=(e['y0'] + e['y1']) / 2, L=e['L'], d=e['d'], Hc=e['Hc'], Hp=e['Hp'], tip=e['tip'], legs=e['tip'] - NECK > 0.3))
    elif t == 'plataforma':
        box(e['x0'], e['x1'], e['y0'], e['y1'], e['z0'], e['z1'], 'grade', 'line')
        for (x, y) in ((e['x0'], e['y0']), (e['x1'] - 0.1, e['y0']), (e['x0'], e['y1'] - 0.1), (e['x1'] - 0.1, e['y1'] - 0.1)):
            box(x, x + 0.1, y, y + 0.1, 0, e['z0'], 'aco_azul', 'line')
        h = e['z1'] + 1.1
        box(e['x0'], e['x0'] + 0.05, e['y0'], e['y1'], h - 0.05, h, 'amarelo', 'line'); box(e['x1'] - 0.05, e['x1'], e['y0'], e['y1'], h - 0.05, h, 'amarelo', 'line')
        box(e['x0'], e['x1'], e['y0'], e['y0'] + 0.05, h - 0.05, h, 'amarelo', 'line')
        for yy in [e['y0'] + i * 0.9 for i in range(int((e['y1'] - e['y0']) / 0.9) + 1)]:
            box(e['x0'], e['x0'] + 0.05, yy, yy + 0.05, e['z1'], h, 'amarelo', 'line'); box(e['x1'] - 0.05, e['x1'], yy, yy + 0.05, e['z1'], h, 'amarelo', 'line')
    elif t == 'portico':
        for (x, y) in ((e['x0'], e['y0']), (e['x1'] - 0.12, e['y0']), (e['x0'], e['y1'] - 0.12), (e['x1'] - 0.12, e['y1'] - 0.12)):
            box(x, x + 0.12, y, y + 0.12, 0, e['z1'], 'aco_azul', 'line')
        box(e['x0'], e['x1'], e['y0'], e['y0'] + 0.12, e['z1'] - 0.15, e['z1'], 'aco_azul', 'line'); box(e['x0'], e['x1'], e['y1'] - 0.12, e['y1'], e['z1'] - 0.15, e['z1'], 'aco_azul', 'line')
        box(e['x0'] + 1.1, e['x0'] + 1.3, e['y0'], e['y1'], e['z1'] - 0.2, e['z1'] - 0.05, 'aco_azul', 'line')
        box(2.75, 3.85, 60.95, 62.05, 1.2, 2.45, 'bigbag', 'line')
    elif t == 'ensaque':
        n = max(1, round((e['y1'] - e['y0']) / 0.8))
        for i in range(n):
            y = e['y0'] + 0.15 + i * (e['y1'] - e['y0']) / n
            box((e['x0'] + e['x1']) / 2 - 0.25, (e['x0'] + e['x1']) / 2 + 0.25, y, y + 0.5, 0, 0.95, 'saca', 'line')
    elif t == 'maquina':
        box(e['x0'], e['x1'], e['y0'], e['y1'], e['z0'], e['z1'], 'maquina', 'line')
        if e['z0'] > 0.05 and e['key'] not in ('catador', 'satake'):
            box(e['x0'] + 0.1, e['x1'] - 0.1, e['y0'] + 0.1, e['y1'] - 0.1, 0, e['z0'], 'aco_azul', 'line')
    elif t == 'elevador':
        box(e['x0'], e['x1'], e['y0'], e['y1'], max(e['z0'], 0), e['z1'], 'elevador', 'line')
    elif t == 'tecnico':
        CYL.append([(e['x0'] + e['x1']) / 2, (e['y0'] + e['y1']) / 2, 1.0, 0, e['z1'], 'filtro', 'ext'])
    elif t == 'duto':
        box(e['x0'], e['x1'], e['y0'], e['y1'], e['z0'], e['z1'], 'inox', 'line')
BIC = [[list(a), list(b)] for _, a, b in BICAS]
for p in PAL:
    box(p['x0'], p['x1'], p['y0'], p['y1'], 0, 1.6 if p['zona'] == 'fracoes' else 2.0, {'bruto': 'saca2', 'aprovado': 'saca', 'fracoes': 'saca3'}[p['zona']], 'line')
# área externa
for e in EXT:
    mat = {'jardim': 'grama', 'piso': 'piso_ext', 'vaga': 'piso_ext2', 'servico': 'piso_ext', 'patio': 'piso_ext2', 'tecnica': 'piso_ext2', 'glp': 'piso_ext2'}[e['tipo']]
    box(e['x0'], e['x1'], e['y0'], e['y1'], -0.03, 0.005, mat, 'site')
    if e['tipo'] == 'glp':
        box(e['x0'], e['x1'], e['y0'], e['y1'], 0, 2.2, 'glp', 'ext')
for o, c, a, b in MUROS:
    box(c - 0.15 if c > 0 else 0, c if c > 0 else 0.15, a, b, 0, 2.5, 'muro', 'site')
box(12.8, 15.0, -0.05, 0.05, 0, 2.2, 'gradil', 'site')
box(3.0, 13.0, 71.95, 72.05, 0, 2.4, 'gradil', 'site')
box(13.4, 14.6, 71.95, 72.05, 0, 2.2, 'gradil', 'site')
for (x0, x1) in ((0.6, 2.4), (6.9, 7.6)):
    box(x0, x1, 3.8, 4.4, 0, 0.45, 'concreto', 'site')
open('model3d.json', 'w').write(json.dumps(dict(B=B, CYL=CYL, SPEC=SPEC, BIC=BIC)))
print(len(B), 'caixas', len(CYL), 'cilindros', len(SPEC), 'especiais')
