"""Desenhos em SVG gerados do modelo (escala real: 1 unidade = 1 cm no papel ÷ escala).
Orientação de todas as plantas: Rua A (principal) à ESQUERDA, Rua B (serviço) à DIREITA; divisa oeste em cima, passagem leste embaixo."""
import math
from model import *

K = 100.0                 # unidades SVG por metro
INK = '#1f241d'; POCHE = '#2a2d28'; DIM = '#5d6457'; GOLD = '#B98543'; GREEN = '#253422'; SALVIA = '#6F8266'
FILL = {'balcao': '#c9b18a', 'bancada': '#ddd3c1', 'mesa': '#e7dccb', 'cadeira': '#cfc6b5', 'sofa': '#b9a98d', 'armario': '#d8cdbb',
        'estante': '#e2d7c3', 'eq': '#7d8a78', 'pia': '#c7d6de', 'loucas': '#ffffff', 'painel': '#8a6440', 'torrador': '#6b4a35',
        'ciclone': '#9a9a9a', 'reserva': 'none', 'palete': '#e0cfa8', 'tubo': '#9a7a4a', 'silo': '#b8b8b2', 'painel_el': '#9fa9b6',
        'box': '#e9f0f3', 'cama': '#efe8dc', 'jardim': '#b8c9a8'}

def br(v, n=2): return f'{v:,.{n}f}'.replace(',', 'X').replace('.', ',').replace('X', '.')
def f(v): return f'{v:.1f}'

class Sheet:
    """viewport de planta: model (x,y) → svg (sx=y, sy=x). escala 1:esc."""
    def __init__(s, y0, y1, x0, x1, esc, pad=(1.2, 1.2, 1.2, 1.2)):
        s.y0, s.y1, s.x0, s.x1, s.esc = y0, y1, x0, x1, esc
        s.pl, s.pt, s.pr, s.pb = pad   # margens em metros (esq, topo, dir, base)
        s.o = []
    def mm(s, v): return v * s.esc / 1000 * K        # mm no papel → unidades svg
    def X(s, y): return (y - s.y0 + s.pl) * K
    def Y(s, x): return (x - s.x0 + s.pt) * K
    def P(s, x, y): return f'{s.X(y):.1f},{s.Y(x):.1f}'
    def rect(s, x0, x1, y0, y1, **a):
        at = ' '.join(f'{k.replace("_", "-")}="{v}"' for k, v in a.items())
        s.o.append(f'<rect x="{s.X(min(y0,y1)):.1f}" y="{s.Y(min(x0,x1)):.1f}" width="{abs(y1-y0)*K:.1f}" height="{abs(x1-x0)*K:.1f}" {at}/>')
    def poly(s, pts, **a):
        at = ' '.join(f'{k.replace("_", "-")}="{v}"' for k, v in a.items())
        s.o.append(f'<polygon points="{" ".join(s.P(x, y) for x, y in pts)}" {at}/>')
    def line(s, x1, y1, x2, y2, **a):
        at = ' '.join(f'{k.replace("_", "-")}="{v}"' for k, v in a.items())
        s.o.append(f'<line x1="{s.X(y1):.1f}" y1="{s.Y(x1):.1f}" x2="{s.X(y2):.1f}" y2="{s.Y(x2):.1f}" {at}/>')
    def text(s, x, y, t, size=2.2, anchor='middle', weight=400, fill=INK, rot=0, family='Inter', italic=False):
        fs = s.mm(size)
        tr = f' transform="rotate({rot} {s.X(y):.1f} {s.Y(x):.1f})"' if rot else ''
        st = ' font-style="italic"' if italic else ''
        s.o.append(f'<text x="{s.X(y):.1f}" y="{s.Y(x):.1f}" font-size="{fs:.1f}" text-anchor="{anchor}" font-weight="{weight}" fill="{fill}" font-family="{family}"{st}{tr}>{t}</text>')
    def raw(s, t): s.o.append(t)
    def svg(s, extra_defs=''):
        Wm = (s.y1 - s.y0 + s.pl + s.pr); Hm = (s.x1 - s.x0 + s.pt + s.pb)
        wmm = Wm * 1000 / s.esc; hmm = Hm * 1000 / s.esc
        return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {Wm*K:.0f} {Hm*K:.0f}" width="{wmm:.1f}mm" height="{hmm:.1f}mm">'
                f'<defs>{DEFS}{extra_defs}</defs>{"".join(s.o)}</svg>')

DEFS = ('<pattern id="hz" width="18" height="18" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><line x1="0" y1="0" x2="0" y2="18" stroke="#8fa38a" stroke-width="3"/></pattern>'
        '<pattern id="grass" width="40" height="40" patternUnits="userSpaceOnUse"><rect width="40" height="40" fill="#cfdcc1"/><circle cx="10" cy="12" r="3" fill="#a9bf96"/><circle cx="30" cy="30" r="3" fill="#a9bf96"/></pattern>'
        '<pattern id="pave" width="30" height="30" patternUnits="userSpaceOnUse"><rect width="30" height="30" fill="#ece8df"/><path d="M0,15 H30 M15,0 V15 M0,30 M7,15 V30 M22,15 V30" stroke="#d8d1c3" stroke-width="1.5"/></pattern>'
        '<pattern id="road" width="60" height="60" patternUnits="userSpaceOnUse"><rect width="60" height="60" fill="#5e615c"/></pattern>'
        '<marker id="ar" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="5" markerHeight="5" orient="auto"><path d="M0,0 L10,5 L0,10 z" fill="context-stroke"/></marker>')

# ------------------------------------------------------------------------------------------------- paredes com aberturas
def wall_pieces(w, at_z=1.2):
    """pedaços cheios da parede no plano de corte (z = 1,20 m)."""
    ops = [o for o in O if o['pav'] == w['pav'] and o['o'] == w['o'] and abs(o['c'] - w['c']) < 1e-6 and o['a1'] > w['a'] + 1e-6 and o['a0'] < w['b'] - 1e-6]
    cut = sorted([(max(o['a0'], w['a']), min(o['a1'], w['b'])) for o in ops if o['sill'] <= at_z <= o['head']])
    pieces = []; cur = w['a']
    for a, b in cut:
        if a > cur + 1e-6: pieces.append((cur, a))
        cur = max(cur, b)
    if cur < w['b'] - 1e-6: pieces.append((cur, w['b']))
    return pieces, ops

def draw_walls(s, pav, x_rng=None):
    for w in W[pav]:
        pieces, ops = wall_pieces(w)
        t = w['t']
        # extensões nas pontas para fechar cantos
        for a, b in pieces:
            a2 = a - (t / 2 if abs(a - w['a']) < 1e-6 else 0); b2 = b + (t / 2 if abs(b - w['b']) < 1e-6 else 0)
            if w['o'] == 'h': s.rect(a2, b2, w['c'] - t / 2, w['c'] + t / 2, fill=POCHE)
            else: s.rect(w['c'] - t / 2, w['c'] + t / 2, a2, b2, fill=POCHE)
        for o in ops: draw_opening(s, o, t)

def draw_opening(s, o, t):
    lw = s.mm(0.18); thin = s.mm(0.13)
    c, a0, a1 = o['c'], o['a0'], o['a1']; w = a1 - a0
    def L(u1, v1, u2, v2, **k):   # u ao longo da parede, v perpendicular (offset)
        if o['o'] == 'h': s.line(u1, c + v1, u2, c + v2, **k)
        else: s.line(c + v1, u1, c + v2, u2, **k)
    tp = o['tipo']
    if tp in ('janela', 'pele', 'balcao'):
        col = '#3f6f8a' if tp != 'balcao' else GOLD
        L(a0, -t / 2, a1, -t / 2, stroke=INK, stroke_width=thin); L(a0, t / 2, a1, t / 2, stroke=INK, stroke_width=thin)
        L(a0, 0, a1, 0, stroke=col, stroke_width=s.mm(0.3 if tp == 'pele' else 0.22))
        L(a0, -t / 2, a0, t / 2, stroke=INK, stroke_width=thin); L(a1, -t / 2, a1, t / 2, stroke=INK, stroke_width=thin)
        return
    if tp == 'alta':
        if o['sill'] > 4: return
        L(a0, 0, a1, 0, stroke='#3f6f8a', stroke_width=thin, stroke_dasharray=f'{s.mm(1)} {s.mm(0.6)}')
        return
    if tp == 'vao': return
    sw = o['sw']
    col = {'vidro': '#3f6f8a', 'cf': '#a33b2b'}.get(tp, INK)
    def pt(u, v):   # ponto (u ao longo, v offset) → (x, y) modelo
        return (u, c + v) if o['o'] == 'h' else (c + v, u)
    def arc(hu, su, sv, eu, ev, r):
        H = pt(hu, 0); S_ = pt(su, sv); E_ = pt(eu, ev)
        hx, hy = s.X(H[1]), s.Y(H[0]); sx, sy = s.X(S_[1]), s.Y(S_[0]); ex_, ey = s.X(E_[1]), s.Y(E_[0])
        cr = (sx - hx) * (ey - hy) - (sy - hy) * (ex_ - hx)
        sweep = 1 if cr > 0 else 0
        s.raw(f'<path d="M{sx:.1f},{sy:.1f} A{r*K:.1f},{r*K:.1f} 0 0 {sweep} {ex_:.1f},{ey:.1f}" fill="none" stroke="{DIM}" stroke-width="{thin:.1f}" stroke-dasharray="{s.mm(.8):.1f} {s.mm(.5):.1f}"/>')
    if tp in ('porta', 'vidro', 'cf'):
        L(a0, 0, a0, w * sw, stroke=col, stroke_width=lw)
        arc(a0, a0, w * sw, a1, 0, w)
    elif tp == 'porta2':
        m = (a0 + a1) / 2; hw = w / 2
        for h in (a0, a1):
            L(h, 0, h, hw * sw, stroke=col, stroke_width=lw)
            arc(h, h, hw * sw, m, 0, hw)
    elif tp == 'correr':
        L(a0, -0.03, (a0 + a1) / 2 + 0.1, -0.03, stroke=INK, stroke_width=lw); L((a0 + a1) / 2 - 0.1, 0.03, a1, 0.03, stroke=INK, stroke_width=lw)
    elif tp in ('rapida', 'portao'):
        L(a0, 0, a1, 0, stroke='#2f5d8a', stroke_width=s.mm(0.35), stroke_dasharray=f'{s.mm(1.6)} {s.mm(0.8)}')

# ------------------------------------------------------------------------------------------------- mobiliário
def draw_items(s, pav, numbers=True, small=False):
    lw = s.mm(0.1)
    for it_ in F:
        if it_['pav'] != pav: continue
        tp = it_['tipo']; x0, x1, y0, y1 = it_['x0'], it_['x1'], it_['y0'], it_['y1']
        if tp == 'reserva':
            s.rect(x0, x1, y0, y1, fill='none', stroke=GOLD, stroke_width=s.mm(0.25), stroke_dasharray=f'{s.mm(1.5)} {s.mm(0.8)}')
        elif tp == 'tubo':
            s.line((x0 + x1) / 2, y0, (x0 + x1) / 2, y1, stroke='#8a6a3a', stroke_width=s.mm(0.35), stroke_dasharray=f'{s.mm(1.2)} {s.mm(0.6)}')
        elif tp in ('silo', 'ciclone'):
            cx, cy, r = (x0 + x1) / 2, (y0 + y1) / 2, min(x1 - x0, y1 - y0) / 2
            s.raw(f'<circle cx="{s.X(cy):.1f}" cy="{s.Y(cx):.1f}" r="{r*K:.1f}" fill="{FILL[tp]}" stroke="{INK}" stroke-width="{lw:.1f}"/>')
        elif tp == 'cadeira':
            s.rect(x0, x1, y0, y1, fill=FILL[tp], stroke=INK, stroke_width=lw, rx=s.mm(0.4))
        elif tp == 'loucas':
            cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
            s.raw(f'<ellipse cx="{s.X(cy):.1f}" cy="{s.Y(cx):.1f}" rx="{(y1-y0)/2*K:.1f}" ry="{(x1-x0)/2*K:.1f}" fill="#fff" stroke="{INK}" stroke-width="{lw:.1f}"/>')
        elif tp == 'box':
            s.rect(x0, x1, y0, y1, fill=FILL[tp], stroke=INK, stroke_width=lw); s.line(x0, y0, x1, y1, stroke=DIM, stroke_width=lw); s.line(x1, y0, x0, y1, stroke=DIM, stroke_width=lw)
        elif tp == 'palete':
            s.rect(x0, x1, y0, y1, fill=FILL[tp], stroke='#a8946a', stroke_width=lw)
            s.line(x0, y0, x1, y1, stroke='#a8946a', stroke_width=lw)
        elif tp == 'cama':
            s.rect(x0, x1, y0, y1, fill=FILL[tp], stroke=INK, stroke_width=lw)
            s.rect(x0 + 0.1, x1 - 0.1, y0 + 0.05, y0 + 0.45, fill='#fff', stroke=INK, stroke_width=lw)
        else:
            dark = tp in ('eq', 'torrador', 'painel')
            s.rect(x0, x1, y0, y1, fill=FILL.get(tp, '#ddd'), stroke=INK, stroke_width=lw, fill_opacity=0.95 if dark else 1)
        if numbers and it_['n']:
            cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
            r = s.mm(1.5)
            s.raw(f'<circle cx="{s.X(cy):.1f}" cy="{s.Y(cx):.1f}" r="{r:.1f}" fill="#fff" stroke="{GOLD}" stroke-width="{s.mm(.2):.1f}"/>')
            s.raw(f'<text x="{s.X(cy):.1f}" y="{s.Y(cx)+r*0.38:.1f}" font-size="{s.mm(1.7):.1f}" text-anchor="middle" font-weight="700" fill="{INK}" font-family="Inter">{it_["n"]}</text>')

def draw_stair(s, pav):
    lw = s.mm(0.12)
    e = ESCADA
    nst = 10; dy = (ESC_Y[1] - ESC_Y[0]) / nst
    for (a, b) in (ESC_L1, ESC_L2):
        for i in range(nst + 1):
            yy = ESC_Y[0] + i * dy
            s.line(a, yy, b, yy, stroke=INK, stroke_width=lw)
        s.line(a, ESC_Y[0], a, ESC_Y[1], stroke=INK, stroke_width=lw); s.line(b, ESC_Y[0], b, ESC_Y[1], stroke=INK, stroke_width=lw)
    s.rect(ESC_L1[0], ESC_L2[1], ESC_PATAMAR[0], ESC_PATAMAR[1], fill='none', stroke=INK, stroke_width=lw)
    # setas: sobe no lance 1 (para o fundo), volta no lance 2
    m1 = sum(ESC_L1) / 2; m2 = sum(ESC_L2) / 2
    s.raw(f'<path d="M{s.X(ESC_Y[0]+0.1):.1f},{s.Y(m1):.1f} L{s.X(9.5):.1f},{s.Y(m1):.1f} L{s.X(9.5):.1f},{s.Y(m2):.1f} L{s.X(ESC_Y[0]+0.2):.1f},{s.Y(m2):.1f}" fill="none" stroke="{GOLD}" stroke-width="{s.mm(.3):.1f}" marker-end="url(#ar)"/>')
    s.text(m1 - 0.25, ESC_Y[0] + 0.5, 'SOBE' if pav == 'T' else '', 1.4, weight=600, fill=GOLD)
    if pav == 'S':
        s.rect(ESC_L1[0], ESC_L2[1], ESC_Y[0], ESC_PATAMAR[1], fill='none', stroke=DIM, stroke_width=lw, stroke_dasharray=f'{s.mm(1)} {s.mm(.6)}')
        s.text(m1 - 0.25, ESC_Y[0] + 0.6, 'CHEGADA', 1.4, weight=600, fill=GOLD)

# ------------------------------------------------------------------------------------------------- linha de rebeneficiamento
CL = dict(maq='#253422', moega='#dfe3d7', mline='#253422', elev='#B98543', plat='#8fa38a', ens='#f3e7cf', tec='#c9ced6')
def draw_line(s, numbers=True):
    lw = s.mm(0.12)
    # corredor e zonas
    s.rect(CORREDOR_G[0], CORREDOR_G[1], 42.25, 62.75, fill='#e9eff3')
    s.text(sum(CORREDOR_G) / 2 + 0.15, 57.2, 'CORREDOR DE EMPILHADEIRA / PALETEIRA — 3,00 m', 1.9, fill='#4d6a80', weight=600)
    for k, nome, ya, yb in ZONAS:
        s.rect(8.7, 14.75, ya - 0.1, yb + 0.05, fill='#faf7f0', stroke='#b9a986', stroke_width=lw, stroke_dasharray=f'{s.mm(1)} {s.mm(.6)}')
    for p in PAL:
        s.rect(p['x0'], p['x1'], p['y0'], p['y1'], fill='#e6dcc6', stroke='#a8946a', stroke_width=lw * 0.8)
    for k, nome, ya, yb in ZONAS:
        s.text(14.45, (ya + yb) / 2, f'{nome.upper()} · {CAP_ZONA[k]} pal. ≈ {CAP_ZONA[k]*SACAS_PALETE} sc', 1.7, weight=600, fill='#6d5a37')
    s.rect(DESCARGA[2] * 0 + 5.25, 10.15, DESCARGA[2], DESCARGA[3], fill='none', stroke='#2f5d8a', stroke_width=lw, stroke_dasharray=f'{s.mm(1)} {s.mm(.6)}')
    s.text(7.8, 61.8, 'ÁREA LIVRE DE DESCARGA', 1.6, fill='#2f5d8a', weight=600)
    order = ['plataforma', 'ensaque', 'tecnico', 'portico', 'duto', 'maquina', 'moega', 'elevador']
    for t in order:
        for e in E:
            if e['tipo'] != t: continue
            x0, x1, y0, y1 = e['x0'], e['x1'], e['y0'], e['y1']
            if t == 'plataforma': s.rect(x0, x1, y0, y1, fill='url(#hz)', stroke=CL['plat'], stroke_width=s.mm(.25))
            elif t == 'ensaque': s.rect(x0, x1, y0, y1, fill=CL['ens'], stroke='#c9a25e', stroke_width=lw, stroke_dasharray=f'{s.mm(.8)} {s.mm(.5)}')
            elif t == 'tecnico': s.rect(x0, x1, y0, y1, fill=CL['tec'], stroke='#7c8594', stroke_width=lw)
            elif t == 'portico': s.rect(x0, x1, y0, y1, fill='none', stroke='#2f5d8a', stroke_width=s.mm(.25), stroke_dasharray=f'{s.mm(1.6)} {s.mm(.6)}')
            elif t == 'duto': s.rect(x0, x1, y0, y1, fill='none', stroke='#8a8a8a', stroke_width=lw, stroke_dasharray=f'{s.mm(.6)} {s.mm(.4)}')
            elif t == 'maquina': s.rect(x0, x1, y0, y1, fill=CL['maq'], rx=s.mm(.6))
            elif t == 'moega':
                s.rect(x0, x1, y0, y1, fill=CL['moega'], stroke=CL['mline'], stroke_width=s.mm(.25))
                s.line(x0, y0, x1, y1, stroke=CL['mline'], stroke_width=lw); s.line(x1, y0, x0, y1, stroke=CL['mline'], stroke_width=lw)
            elif t == 'elevador':
                s.rect(x0, x1, y0, y1, fill=CL['elev'])
                s.rect(x0 - 0.25, x1 + 0.25, y0 - 0.3, y1 + 0.3, fill='none', stroke=CL['elev'], stroke_width=lw, stroke_dasharray=f'{s.mm(.6)} {s.mm(.4)}')
            if numbers and e['key'] in NUM:
                cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
                if t in ('plataforma', 'portico'): cx, cy = x0 + 0.3, y0 + 0.35
                dark = t in ('maquina', 'elevador')
                r = s.mm(1.6)
                s.raw(f'<circle cx="{s.X(cy):.1f}" cy="{s.Y(cx):.1f}" r="{r:.1f}" fill="{"#1d211c" if dark else "#fff"}" stroke="{INK}" stroke-width="{s.mm(.15):.1f}"/>')
                s.raw(f'<text x="{s.X(cy):.1f}" y="{s.Y(cx)+r*0.38:.1f}" font-size="{s.mm(1.7):.1f}" text-anchor="middle" font-weight="700" fill="{"#fff" if dark else INK}" font-family="Inter">{NUM[e["key"]]}</text>')
    # fluxo
    pts = [(XL, 61.5), (XL, 59.95), (XL, 58.2), (XL, 55.1), (XL, 53.1), (XL, 51.0), (XL, 48.3), (4.75, 46.85), (3.75, 45.15), (1.55, 44.45)]
    d = ' '.join(f'{"M" if i == 0 else "L"}{s.X(y):.1f},{s.Y(x):.1f}' for i, (x, y) in enumerate(pts))
    s.raw(f'<path d="{d}" fill="none" stroke="{GOLD}" stroke-width="{s.mm(.45):.1f}" stroke-dasharray="{s.mm(2):.1f} {s.mm(1):.1f}" marker-end="url(#ar)" opacity=".95"/>')

# ------------------------------------------------------------------------------------------------- rótulos e cotas
def label_rooms(s, pav, size=2.3, show_area=True, only=None, skip=(), ids_only=False):
    for r in R:
        if r['pav'] != pav or r['id'] in skip: continue
        if only and r['id'] not in only: continue
        x0, x1, y0, y1 = bbox(r['pts'])
        cx, cy = LABEL_AT.get(r['id'], centroid(r['pts']))
        if not (s.x0 - 0.5 <= cx <= s.x1 + 0.5 and s.y0 - 0.5 <= cy <= s.y1 + 0.5): continue
        if ids_only:
            rr = s.mm(2.0)
            s.raw(f'<circle cx="{s.X(cy):.1f}" cy="{s.Y(cx):.1f}" r="{rr:.1f}" fill="#fff" stroke="{GREEN}" stroke-width="{s.mm(.2):.1f}"/>')
            s.raw(f'<text x="{s.X(cy):.1f}" y="{s.Y(cx)+rr*0.38:.1f}" font-size="{s.mm(1.8):.1f}" text-anchor="middle" font-weight="700" fill="{GREEN}" font-family="Inter">{r["id"]}</text>')
            continue
        nm = r['nome']
        lines = WRAP.get(r['id'], [nm])
        dy = size * 1.15 * s.esc / 1000
        n = len(lines) + (1 if show_area else 0)
        top = cx - (n - 1) * dy / 2
        for i, ln in enumerate(lines):
            s.text(top + i * dy + dy * 0.3, cy, ln.upper(), size, weight=700, fill=GREEN)
        if show_area:
            sub = f'{br(r["area"])} m²' + (f' · PD {br(r["h"])}' if r['h'] and r['id'] not in ('25',) else (f' · PD livre {br(GALPAO_LIVRE)}' if r['id'] == '25' else ''))
            s.text(top + len(lines) * dy + dy * 0.3, cy, sub, size * 0.78, fill=SALVIA, weight=500)
        s.text(top - dy * 0.75, cy, r['id'], size * 0.7, fill=GOLD, weight=700)

LABEL_AT = {'01': (3.8, 7.6), '04': (1.4, 18.9), '25': (11.8, 56.5), '15': (5.6, 34.6), '16': (7.5, 35.5), '06': (7.5, 15.0), '12': (7.5, 21.5),
            '21': (5.8, 39.5), '22': (7.5, 41.3), 'S7': (8.6, 17.4), 'S3': (9.6, 8.6), '20': (1.6, 40.4), '19': (11.4, 34.0), '18': (11.6, 29.2),
            '17': (11.4, 25.2), '13': (2.0, 24.6), '14': (5.0, 23.8), 'S9': (3.4, 15.0), '02': (10.4, 13.7), '03': (9.4, 9.2), '10': (1.9, 8.3),
            '11': (1.4, 11.7), 'S2': (6.4, 6.6), 'S5': (12.3, 12.3), 'S6': (1.4, 11.0), '23': (10.8, 38.2), '24': (10.8, 40.7), '09': (11.5, 17.6),
            '05': (1.2, 15.6)}
WRAP = {'01': ['Hall / Recepção'], '02': ['Sala de café', 'Ornatto'], '03': ['Escritório'], '04': ['Sala de prova'], '05': ['Amostras'],
        '06': ['Circ.'], '07': ['WC PNE', 'masc.'], '08': ['WC PNE', 'fem.'], '09': ['Copa', 'cafeteria'], '10': ['Escada', 'privativa'],
        '11': ['Depósito', 'DML'], '12': ['Passarela'], '13': ['Lab. CQ', 'torra'], '14': ['Refeitório'], '15': ['Sala de', 'torrefação'],
        '16': ['Corredor', 'técnico'], '17': ['Produto acabado', 'e expedição'], '18': ['Envase e', 'embalagem'], '19': ['Descanso', 'e moagem'],
        '20': ['Sala técnica'], '21': ['Transf.', 'verde'], '22': ['Antec.'], '23': ['Vestiário masc.'], '24': ['Vestiário fem.'],
        '25': ['Galpão de rebeneficiamento'], 'S1': ['Escada'], 'S2': ['Estar / copa'], 'S3': ['Suíte 1'], 'S4': ['Banho'], 'S5': ['Circulação'],
        'S6': ['Lavand.'], 'S7': ['Suíte 2'], 'S8': ['Banho'], 'S9': ['Terraço', 'coberto']}

def dim_chain_h(s, ys, x, txt_side=-1, size=1.8, overall=True, off=0.0):
    """cadeia de cotas ao longo de y (horizontal no papel), linha em x (modelo)."""
    lw = s.mm(0.12); tk = s.mm(1.2)
    ys = sorted(set(round(v, 3) for v in ys))
    for a, b in zip(ys, ys[1:]):
        s.line(x, a, x, b, stroke=DIM, stroke_width=lw)
        s.text(x + txt_side * 0.12 * s.esc / 100 + (0.0 if txt_side < 0 else size * s.esc / 1000 * 0.7), (a + b) / 2, br(b - a), size, fill=DIM)
    for v in ys:
        s.raw(f'<line x1="{s.X(v)-tk/2:.1f}" y1="{s.Y(x)+tk/2:.1f}" x2="{s.X(v)+tk/2:.1f}" y2="{s.Y(x)-tk/2:.1f}" stroke="{DIM}" stroke-width="{lw*1.6:.1f}"/>')
        s.line(x - 0.0, v, x + (0.25 if txt_side < 0 else -0.25) * s.esc / 100, v, stroke=DIM, stroke_width=lw * 0.6)
def dim_chain_v(s, xs, y, txt_side=-1, size=1.8):
    lw = s.mm(0.12); tk = s.mm(1.2)
    xs = sorted(set(round(v, 3) for v in xs))
    for a, b in zip(xs, xs[1:]):
        s.line(a, y, b, y, stroke=DIM, stroke_width=lw)
        tx = s.X(y) + (-s.mm(1.0) if txt_side < 0 else s.mm(2.2))
        ty = s.Y((a + b) / 2)
        s.raw(f'<text x="{tx:.1f}" y="{ty:.1f}" font-size="{s.mm(size):.1f}" text-anchor="middle" fill="{DIM}" font-family="Inter" transform="rotate(-90 {tx:.1f} {ty:.1f})">{br(b-a)}</text>')
    for v in xs:
        s.raw(f'<line x1="{s.X(y)-tk/2:.1f}" y1="{s.Y(v)+tk/2:.1f}" x2="{s.X(y)+tk/2:.1f}" y2="{s.Y(v)-tk/2:.1f}" stroke="{DIM}" stroke-width="{lw*1.6:.1f}"/>')

def north(s, x, y, size=8):
    r = s.mm(size) / 2
    cx, cy = s.X(y), s.Y(x)
    s.raw(f'<g><circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r:.1f}" fill="none" stroke="{INK}" stroke-width="{s.mm(.15):.1f}"/>'
          f'<path d="M{cx:.1f},{cy-r:.1f} L{cx+r*0.35:.1f},{cy+r*0.5:.1f} L{cx:.1f},{cy+r*0.25:.1f} L{cx-r*0.35:.1f},{cy+r*0.5:.1f} z" fill="{INK}"/>'
          f'<text x="{cx:.1f}" y="{cy+r+s.mm(2.5):.1f}" font-size="{s.mm(1.8):.1f}" text-anchor="middle" fill="{INK}" font-family="Inter" font-weight="600">N a confirmar</text></g>')

def scalebar(s, x, y, meters=10, step=None):
    step = step or (1 if meters <= 5 else (2 if meters <= 10 else 5))
    h = s.mm(1.4)
    o = []
    n = int(meters / step)
    for i in range(n):
        y0 = y + i * step
        o.append(f'<rect x="{s.X(y0):.1f}" y="{s.Y(x):.1f}" width="{step*K:.1f}" height="{h:.1f}" fill="{INK if i%2==0 else "#fff"}" stroke="{INK}" stroke-width="{s.mm(.12):.1f}"/>')
        o.append(f'<text x="{s.X(y0):.1f}" y="{s.Y(x)-s.mm(.8):.1f}" font-size="{s.mm(1.6):.1f}" text-anchor="middle" fill="{INK}" font-family="Inter">{i*step}</text>')
    o.append(f'<text x="{s.X(y+meters):.1f}" y="{s.Y(x)-s.mm(.8):.1f}" font-size="{s.mm(1.6):.1f}" text-anchor="middle" fill="{INK}" font-family="Inter">{meters} m</text>')
    s.raw(''.join(o))

def section_mark(s, nm, x0, y0, x1, y1, noline=False):
    if not noline: s.line(x0, y0, x1, y1, stroke='#a33b2b', stroke_width=s.mm(.25), stroke_dasharray=f'{s.mm(4)} {s.mm(1)} {s.mm(.6)} {s.mm(1)}')
    for (x, y) in ((x0, y0), (x1, y1)):
        r = s.mm(2.2)
        s.raw(f'<circle cx="{s.X(y):.1f}" cy="{s.Y(x):.1f}" r="{r:.1f}" fill="#a33b2b"/><text x="{s.X(y):.1f}" y="{s.Y(x)+r*0.4:.1f}" font-size="{s.mm(2.2):.1f}" text-anchor="middle" fill="#fff" font-weight="700" font-family="Inter">{nm}</text>')

# ------------------------------------------------------------------------------------------------- PLANTAS
def floor_plan(pav, view, esc, numbers=True, dims=True, rooms_lbl=True, label_size=2.3, line=True, sections=True, ext=True, pad=None, ids_only=False):
    y0, y1, x0, x1 = view
    s = Sheet(y0, y1, x0, x1, esc, pad=pad or (2.2, 2.2, 1.0, 2.6))
    clip_id = f'c{abs(hash((pav, view, esc))) % 100000}'
    s.raw(f'<clipPath id="{clip_id}"><rect x="{s.X(y0-0.3):.1f}" y="{s.Y(x0-0.3):.1f}" width="{(y1-y0+0.6)*K:.1f}" height="{(x1-x0+0.6)*K:.1f}"/></clipPath><g clip-path="url(#{clip_id})">')
    if ext and pav == 'T': draw_ext(s, light=True)
    for r in R:
        if r['pav'] != pav: continue
        fill = SETOR[r['setor']]['c'] if r['id'] != 'S9' else '#efe7d6'
        s.poly(r['pts'], fill=fill)
    if pav == 'S':
        # projeção do térreo (contorno do bloco social) e laje
        for b in BLOCOS:
            if b['k'] in ('torra', 'link'):
                s.rect(b['x0'], b['x1'], max(b['y0'], y0), min(b['y1'], y1), fill='#f3f1ec', stroke=DIM, stroke_width=s.mm(.1))
        for a, c0, c1, c2 in TERRACO_PARAPEITO:
            if a == 'h': s.rect(c1, c2, c0 - 0.075, c0 + 0.075, fill=POCHE)
            else: s.rect(c0, c0 + 0.15, c1, c2, fill=POCHE)
        for k in range(8):   # pergolado
            yy = 13.4 + k * 0.85
            s.line(0.1, yy, 6.7, yy, stroke='#8a6440', stroke_width=s.mm(.18), stroke_dasharray=f'{s.mm(.6)} {s.mm(.4)}')
    if pav == 'T' and line: draw_line(s, numbers)
    draw_items(s, pav, numbers)
    draw_stair(s, pav)
    draw_walls(s, pav)
    if rooms_lbl: label_rooms(s, pav, label_size, ids_only=ids_only)
    s.raw('</g>')
    if dims:
        ws = W[pav]
        ys = [w['c'] for w in ws if w['o'] == 'h' and y0 - 1e-6 <= w['c'] <= y1 + 1e-6]
        ys = [v for v in ys if v not in (40.6,)]
        xs = [w['c'] for w in ws if w['o'] == 'v' and x0 - 1e-6 <= w['c'] <= x1 + 1e-6]
        xs += [x0, x1] if pav == 'T' else []
        dim_chain_h(s, ys, x0 - 0.9 * esc / 100, size=1.8)
        dim_chain_h(s, [min(ys), max(ys)], x0 - 1.7 * esc / 100, size=1.9)
        dim_chain_v(s, xs + [x0, x1], y0 - 0.9 * esc / 100, size=1.8)
    return s

def draw_ext(s, light=False, flows=False):
    lw = s.mm(0.12)
    for e in EXT:
        fill = {'jardim': 'url(#grass)', 'piso': 'url(#pave)', 'vaga': '#e9e6df', 'servico': 'url(#pave)', 'patio': '#e4e1d9',
                'tecnica': '#e4e1d9', 'glp': '#f2dede'}[e['tipo']]
        s.rect(e['x0'], e['x1'], e['y0'], e['y1'], fill=fill, stroke=('#c9c3b5' if e['tipo'] != 'glp' else '#a33b2b'), stroke_width=lw)
        if e['tipo'] == 'vaga':
            s.text((e['x0'] + e['x1']) / 2 + 0.2, (e['y0'] + e['y1']) / 2, 'PNE' if e.get('pne') else 'VAGA', 1.8, fill=DIM, weight=600)
            if e.get('pne'):
                s.rect(e['x0'], e['x0'] + 1.2, e['y0'], e['y1'], fill='url(#hz)')
        if e['tipo'] == 'glp':
            s.text((e['x0'] + e['x1']) / 2 + 0.2, (e['y0'] + e['y1']) / 2, 'GLP', 1.8, fill='#a33b2b', weight=700)
    # marquise
    m = MARQUISE
    s.rect(m['x0'], m['x1'], m['y0'], m['y1'], fill='none', stroke=GREEN, stroke_width=s.mm(.2), stroke_dasharray=f'{s.mm(3)} {s.mm(1)}')
    s.text(m['x0'] + 0.6, (m['y0'] + m['y1']) / 2, 'MARQUISE ATIRANTADA +5,60 (projeção)', 1.7, fill=GREEN, weight=600)
    # muros e portões
    for o, c, a, b in MUROS:
        if o == 'v': s.rect(c - 0.14 if c > 0 else c, c + 0.14 if c == 0 else c, a, b, fill=POCHE)
    for p in PORTOES:
        s.line(p['a0'], p['y'], p['a1'], p['y'], stroke='#2f5d8a', stroke_width=s.mm(.4), stroke_dasharray=f'{s.mm(1.6)} {s.mm(.8)}')
    # limite do lote
    s.rect(0, 15, 0, 72, fill='none', stroke='#a33b2b', stroke_width=s.mm(.2), stroke_dasharray=f'{s.mm(5)} {s.mm(1)} {s.mm(.6)} {s.mm(1)}')
