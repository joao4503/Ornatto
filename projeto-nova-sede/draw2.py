"""Fachadas, cortes, cobertura, implantação, fluxogramas e corte da linha — todos a partir de model.py."""
import math, base64, re
from model import *
from draw import Sheet, br, K, INK, POCHE, DIM, GOLD, GREEN, SALVIA, DEFS, draw_ext, north, scalebar, section_mark, CL

ASSET = '/home/claude/joao4503/ornatto/instagram/assets/'
def _svg_data(fn, recolor=None):
    t = open(ASSET + fn).read()
    if recolor:
        for a, b in recolor.items(): t = t.replace(a, b)
    return 'data:image/svg+xml;base64,' + base64.b64encode(t.encode()).decode()
WORDMARK = _svg_data('logo-tipografico-color.svg')                # creme + dourado (para fundo verde)
SYMBOL = _svg_data('simbolo-color.svg')
SYMBOL_BRONZE = _svg_data('simbolo-color.svg', {'rgb(90.196228%, 65.882874%, 37.646484%)': 'rgb(72.5%, 52.2%, 26.3%)'})

MAT = dict(concreto='#cfcbc2', concreto2='#bdb8ae', verde='#2c3b29', verde_rib='#3a4b36', vidro='#a9c1c9', caixilho='#3b3328',
           madeira='#9a6b43', bloco='#c8c3b8', metal='#58605a', ceu='none', solo='#e9e4da', telha='#7d837c')

class Elev:
    """desenho em elevação: h (m) horizontal, z (m) vertical. escala 1:esc."""
    def __init__(s, h0, h1, z0, z1, esc, pad=(1.5, 1.5, 1.5, 2.2)):
        s.h0, s.h1, s.z0, s.z1, s.esc = h0, h1, z0, z1, esc
        s.pl, s.pt, s.pr, s.pb = pad; s.o = []
    def mm(s, v): return v * s.esc / 1000 * K
    def H(s, h): return (h - s.h0 + s.pl) * K
    def Z(s, z): return (s.z1 - z + s.pt) * K
    def rect(s, h0, h1, z0, z1, **a):
        at = ' '.join(f'{k.replace("_", "-")}="{v}"' for k, v in a.items())
        s.o.append(f'<rect x="{s.H(min(h0,h1)):.1f}" y="{s.Z(max(z0,z1)):.1f}" width="{abs(h1-h0)*K:.1f}" height="{abs(z1-z0)*K:.1f}" {at}/>')
    def line(s, h1, z1, h2, z2, **a):
        at = ' '.join(f'{k.replace("_", "-")}="{v}"' for k, v in a.items())
        s.o.append(f'<line x1="{s.H(h1):.1f}" y1="{s.Z(z1):.1f}" x2="{s.H(h2):.1f}" y2="{s.Z(z2):.1f}" {at}/>')
    def poly(s, pts, **a):
        at = ' '.join(f'{k.replace("_", "-")}="{v}"' for k, v in a.items())
        s.o.append(f'<polygon points="{" ".join(f"{s.H(h):.1f},{s.Z(z):.1f}" for h, z in pts)}" {at}/>')
    def text(s, h, z, t, size=2.2, anchor='middle', weight=400, fill=INK, rot=0):
        tr = f' transform="rotate({rot} {s.H(h):.1f} {s.Z(z):.1f})"' if rot else ''
        s.o.append(f'<text x="{s.H(h):.1f}" y="{s.Z(z):.1f}" font-size="{s.mm(size):.1f}" text-anchor="{anchor}" font-weight="{weight}" fill="{fill}" font-family="Inter"{tr}>{t}</text>')
    def image(s, h0, h1, z0, z1, href, ratio='xMidYMid meet'):
        s.o.append(f'<image href="{href}" x="{s.H(h0):.1f}" y="{s.Z(z1):.1f}" width="{(h1-h0)*K:.1f}" height="{(z1-z0)*K:.1f}" preserveAspectRatio="{ratio}"/>')
    def raw(s, t): s.o.append(t)
    def svg(s):
        Wm = s.h1 - s.h0 + s.pl + s.pr; Hm = s.z1 - s.z0 + s.pt + s.pb
        return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {Wm*K:.0f} {Hm*K:.0f}" width="{Wm*1000/s.esc:.1f}mm" height="{Hm*1000/s.esc:.1f}mm">'
                f'<defs>{DEFS}</defs>{"".join(s.o)}</svg>')

def levels(e, items, hpos, side='left'):
    for z, t in items:
        hh = hpos
        e.line(hh - 0.4 * e.esc / 100, z, hh + 0.4 * e.esc / 100, z, stroke=INK, stroke_width=e.mm(.15))
        e.poly([(hh, z), (hh - 0.12 * e.esc / 100, z + 0.18 * e.esc / 100), (hh + 0.12 * e.esc / 100, z + 0.18 * e.esc / 100)], fill=INK)
        e.text(hh + (0.5 if side == 'left' else -0.5) * e.esc / 100 * (-1 if side == 'left' else 1) * -1, z + 0.08 * e.esc / 100, t, 1.8,
               anchor='start' if side != 'left' else 'end', fill=INK)

def person(e, h, z=0, hgt=1.75, col='#5f655c'):
    w = 0.5
    e.raw(f'<g fill="{col}" opacity=".85"><circle cx="{e.H(h):.1f}" cy="{e.Z(z+hgt-0.12):.1f}" r="{0.12*K:.1f}"/>'
          f'<rect x="{e.H(h-w/2+0.05):.1f}" y="{e.Z(z+hgt-0.26):.1f}" width="{(w-0.1)*K:.1f}" height="{0.75*K:.1f}" rx="{0.12*K:.1f}"/>'
          f'<rect x="{e.H(h-0.16):.1f}" y="{e.Z(z+0.85):.1f}" width="{0.13*K:.1f}" height="{0.85*K:.1f}"/><rect x="{e.H(h+0.03):.1f}" y="{e.Z(z+0.85):.1f}" width="{0.13*K:.1f}" height="{0.85*K:.1f}"/></g>')

def tree(e, h, r=1.6, hgt=5.0):
    e.raw(f'<g opacity=".55"><rect x="{e.H(h-0.08):.1f}" y="{e.Z(hgt-r):.1f}" width="{0.16*K:.1f}" height="{(hgt-r)*K:.1f}" fill="#6b5a44"/>'
          f'<ellipse cx="{e.H(h):.1f}" cy="{e.Z(hgt-r*0.9):.1f}" rx="{r*K:.1f}" ry="{r*0.9*K:.1f}" fill="#8fa27f"/></g>')

def window(e, h0, h1, z0, z1, kind='janela', frame=MAT['caixilho']):
    e.rect(h0, h1, z0, z1, fill=MAT['vidro'], stroke=frame, stroke_width=e.mm(.25))
    n = max(1, round((h1 - h0) / 1.2))
    for i in range(1, n):
        hh = h0 + i * (h1 - h0) / n
        e.line(hh, z0, hh, z1, stroke=frame, stroke_width=e.mm(.18))
    if kind == 'pele' and z1 - z0 > 2.6:
        e.line(h0, z0 + 2.4, h1, z0 + 2.4, stroke=frame, stroke_width=e.mm(.15))
    e.line(h0 + (h1 - h0) * 0.1, z1 - 0.2, h0 + (h1 - h0) * 0.35, z0 + 0.3, stroke='#ffffff', stroke_width=e.mm(.2), opacity='.6')

def door(e, h0, h1, z0, z1, kind):
    if kind in ('portao', 'rapida'):
        e.rect(h0, h1, z0, z1, fill='#4f5a52', stroke=MAT['caixilho'], stroke_width=e.mm(.25))
        k = 0.25
        z = z0 + k
        while z < z1:
            e.line(h0, z, h1, z, stroke='#3d463f', stroke_width=e.mm(.1)); z += k
        return
    if kind in ('vidro', 'correr'):
        window(e, h0, h1, z0, z1)
        return
    e.rect(h0, h1, z0, z1, fill='#7b5a3d' if kind != 'cf' else '#8a3b2b', stroke=MAT['caixilho'], stroke_width=e.mm(.25))

# ------------------------------------------------------------------------------------------- FACHADAS
def facade(side, esc=100):
    """side: A (Rua A, olhando +y), B (Rua B, olhando -y), L (leste, olhando -x), O (oeste, olhando +x)."""
    if side == 'A': hmap = lambda x, y: x; depth = lambda b: b['y0']; span = lambda b: (b['x0'], b['x1']); H0, H1 = -0.5, 15.5
    if side == 'B': hmap = lambda x, y: 15 - x; depth = lambda b: 72 - b['y1']; span = lambda b: (15 - b['x1'], 15 - b['x0']); H0, H1 = -0.5, 15.5
    if side == 'L': hmap = lambda x, y: y; depth = lambda b: 15 - b['x1']; span = lambda b: (b['y0'], b['y1']); H0, H1 = -1, 73
    if side == 'O': hmap = lambda x, y: 72 - y; depth = lambda b: b['x0']; span = lambda b: (72 - b['y1'], 72 - b['y0']); H0, H1 = -1, 73
    e = Elev(H0, H1, -1.0, 12.2, esc, pad=(2.0, 1.0, 2.0, 1.6))
    e.rect(H0 - 2, H1 + 2, -1.0, 0, fill=MAT['solo'])
    blocks = sorted(BLOCOS, key=lambda b: -depth(b))
    for b in blocks:
        h0, h1 = span(b)
        top = b['plat']
        if b['k'] == 'galpao':
            e.rect(h0, h1, 0, 3.0, fill=MAT['bloco'], stroke=INK, stroke_width=e.mm(.2))
            e.rect(h0, h1, 3.0, top, fill=MAT['verde'], stroke=INK, stroke_width=e.mm(.2))
            z = 3.25
            while z < top - 0.1:
                e.line(h0, z, h1, z, stroke=MAT['verde_rib'], stroke_width=e.mm(.12)); z += 0.25
            e.rect(h0, h1, top - 0.12, top, fill='#1f2a1d')
        elif b['k'] == 'torra':
            e.rect(h0, h1, 0, top, fill=MAT['concreto'], stroke=INK, stroke_width=e.mm(.2))
            for zz in (1.5, 3.0, 4.5, 6.0):
                e.line(h0, zz, h1, zz, stroke='#bdb7ab', stroke_width=e.mm(.08))
            e.rect(h0, h1, top - 0.12, top, fill='#9d978c')
        elif b['k'] == 'torre':
            e.rect(h0, h1, 0, top, fill=MAT['verde'], stroke=INK, stroke_width=e.mm(.2))
        elif b['k'] == 'link':
            e.rect(h0, h1, 0, top, fill=MAT['vidro'], stroke=MAT['caixilho'], stroke_width=e.mm(.25))
            e.rect(h0, h1, 3.2, top, fill=MAT['concreto2'])
        else:  # social
            e.rect(h0, h1, 0, LAJE_T, fill=MAT['concreto'], stroke=INK, stroke_width=e.mm(.2))
            e.rect(h0, h1, LAJE_T, top, fill=MAT['verde'], stroke=INK, stroke_width=e.mm(.2))
            e.rect(h0, h1, LAJE_T - 0.3, LAJE_T, fill=MAT['concreto2'])
            e.rect(h0, h1, top - 0.12, top, fill='#1f2a1d')
            if side in ('A',):
                # varanda: brises de madeira na frente da esquadria do estar
                pass
        # aberturas desta face
        face_c = {'A': b['y0'], 'B': b['y1'], 'L': b['x1'], 'O': b['x0']}[side]
        orient = 'h' if side in ('A', 'B') else 'v'
        for o in O:
            if o['o'] != orient or abs(o['c'] - face_c) > 1e-6: continue
            # pertence ao bloco?
            if orient == 'h' and not (b['x0'] - 1e-6 <= o['a0'] and o['a1'] <= b['x1'] + 1e-6): continue
            if orient == 'v' and not (b['y0'] - 1e-6 <= o['a0'] and o['a1'] <= b['y1'] + 1e-6): continue
            if b['k'] == 'torre': continue
            if b['k'] == 'social' and orient == 'h' and o['a1'] <= 2.8 + 1e-6 and side == 'A' and o['pav'] == 'S': continue
            zb = LAJE_T if o['pav'] == 'S' else 0
            if orient == 'h': a0, a1 = hmap(o['a0'], face_c), hmap(o['a1'], face_c)
            else: a0, a1 = hmap(face_c, o['a0']), hmap(face_c, o['a1'])
            a0, a1 = min(a0, a1), max(a0, a1)
            if o['tipo'] in ('janela', 'pele', 'alta', 'balcao'): window(e, a0, a1, zb + o['sill'], zb + o['head'], o['tipo'])
            elif o['tipo'] != 'vao': door(e, a0, a1, zb + o['sill'], zb + o['head'], o['tipo'])
    # elementos específicos
    if side == 'A':
        # torre: símbolo
        e.image(0.4, 2.4, 4.4, 7.6, SYMBOL)
        # marquise de entrada (fascia em madeira) com o nome
        e.rect(2.8, 8.4, 3.30, 3.70, fill=MAT['madeira'], stroke=INK, stroke_width=e.mm(.15))
        e.text(5.6, 3.40, 'CAFÉS ESPECIAIS · CAPELINHA – MG', 1.6, fill='#f4f1ea', weight=600)
        # brises de madeira sobre a esquadria do estar
        for i in range(17):
            hh = 3.1 + i * 0.235
            e.rect(hh, hh + 0.07, LAJE_T + 0.05, LAJE_T + 2.85, fill=MAT['madeira'])
        # logotipo
        e.image(7.3, 12.3, LAJE_T + 0.55, LAJE_T + 2.75, WORDMARK)
        # portão de serviço + gradil
        e.rect(12.8, 15.0, 0, 2.2, fill='none', stroke=MAT['metal'], stroke_width=e.mm(.3))
        for i in range(12):
            hh = 12.85 + i * 0.18
            e.line(hh, 0, hh, 2.2, stroke=MAT['metal'], stroke_width=e.mm(.15))
        e.text(13.9, 2.45, 'serviço', 1.6, fill=DIM)
        door(e, 0.6, 1.6, 0, 2.4, 'porta'); e.text(1.1, 2.6, 'residência', 1.5, fill='#d6c9b8')
        person(e, 5.4); person(e, 9.8, hgt=1.65)
        title = 'FACHADA PRINCIPAL — RUA A'
    elif side == 'B':
        # marquise atirantada
        m = MARQUISE
        h0, h1 = 15 - m['x1'], 15 - m['x0']
        e.rect(h0, h1, m['z'], m['z'] + 0.3, fill='#1f2a1d')
        for hh in (h0 + 0.6, (h0 + h1) / 2, h1 - 0.6):
            e.line(hh, m['z'] + 0.3, hh, 9.7, stroke=INK, stroke_width=e.mm(.15))
        e.image(15 - 10.0, 15 - 5.4, 6.25, 8.45, WORDMARK)
        # filtro, GLP, muro e portão
        e.rect(15 - 2.6, 15 - 0.4, 0, 5.2, fill='#8b918c', stroke=INK, stroke_width=e.mm(.2))
        e.poly([(15 - 2.6, 5.2), (15 - 1.5, 6.2), (15 - 0.4, 5.2)], fill='#8b918c', stroke=INK, stroke_width=e.mm(.2))
        e.text(15 - 1.5, 2.6, 'filtro de', 1.6, fill='#fff'); e.text(15 - 1.5, 2.2, 'mangas', 1.6, fill='#fff')
        e.rect(15 - 13.0, 15 - 3.0, 0, 2.4, fill='none', stroke=MAT['metal'], stroke_width=e.mm(.3))
        for i in range(55):
            hh = 2.05 + i * 0.18
            e.line(hh, 0, hh, 2.4, stroke=MAT['metal'], stroke_width=e.mm(.1), opacity='.7')
        e.text(7.0, 2.65, 'portão de correr 10 m (aberto durante a operação)', 1.6, fill=DIM)
        person(e, 9.0); person(e, 3.8, hgt=1.7)
        title = 'FACHADA POSTERIOR — RUA B (RECEBIMENTO E EXPEDIÇÃO)'
    elif side == 'L':
        e.rect(0, 23, 0, 2.5, fill='#d9d4ca', stroke=INK, stroke_width=e.mm(.15), opacity='.92')     # muro de divisa da passagem (frente)
        e.text(2.2, 1.0, 'muro de divisa 2,50 m (passagem de serviço atrás)', 1.6, fill=DIM, anchor='start')
        m = MARQUISE
        e.rect(m['y0'], m['y1'], m['z'], m['z'] + 0.3, fill='#1f2a1d')
        e.line(m['y1'], m['z'] + 0.3, 63, 9.8, stroke=INK, stroke_width=e.mm(.15))
        e.rect(63, 72, 0, 2.5, fill='#d9d4ca', stroke=INK, stroke_width=e.mm(.15), opacity='.9')
        chim(e, 32.4)
        person(e, 30); person(e, 66)
        title = 'FACHADA LATERAL LESTE (divisa — empenas cegas; passagem de serviço)'
    else:
        e.rect(72 - 5, 72 - 0, 0, 2.5, fill='#d9d4ca', stroke=INK, stroke_width=e.mm(.15))
        e.rect(72 - 23, 72 - 20, 0, 2.5, fill='#d9d4ca', stroke=INK, stroke_width=e.mm(.15))
        e.rect(0, 9, 0, 2.5, fill='#d9d4ca', stroke=INK, stroke_width=e.mm(.15))
        chim(e, 72 - 32.4)
        person(e, 40)
        title = 'FACHADA LATERAL OESTE (divisa — empenas cegas)'
    # cotas de nível
    hp = H1 + 0.6 * esc / 100 if side in ('A', 'B') else H1 + 0.3
    lv = [(0, '±0,00'), (LAJE_T, f'+{br(LAJE_T)}'), (7.6, '+7,60'), (8.6, '+8,60'), (10.5, '+10,50')]
    if side == 'B': lv = [(0, '±0,00'), (5.0, '+5,00'), (MARQUISE['z'], f'+{br(MARQUISE["z"])}'), (10.5, '+10,50')]
    if side in ('L', 'O'): lv = [(0, '±0,00'), (3.4, '+3,40'), (7.0, '+7,00'), (7.6, '+7,60'), (10.5, '+10,50')]
    for z, t in lv:
        e.line(hp - 0.3, z, hp + 0.3, z, stroke=INK, stroke_width=e.mm(.15))
        e.poly([(hp, z), (hp - 0.12 * esc / 100, z + 0.2 * esc / 100), (hp + 0.12 * esc / 100, z + 0.2 * esc / 100)], fill=INK)
        e.text(hp + 0.4, z + 0.06 * esc / 100, t, 1.8, anchor='start')
    e.line(H0 - 1, 0, H1 + 1, 0, stroke=INK, stroke_width=e.mm(.35))
    return e, title

def chim(e, h):
    e.rect(h - 0.2, h + 0.2, 6.4, 11.5, fill='#8c8c8c', stroke=INK, stroke_width=e.mm(.15))
    e.rect(h - 0.35, h + 0.35, 11.5, 11.75, fill='#6f6f6f')
    e.text(h + 0.5, 11.1, 'chaminé do torrador', 1.6, anchor='start', fill=DIM)

# ------------------------------------------------------------------------------------------- CORTES
def section(kind, esc=100):
    """AA: x=7,5 olhando para oeste (h=y). BB: y=46,2 olhando para a Rua B (h=x). CC: y=17,0 (h=x). DD: y=30,0 (h=x)."""
    if kind == 'AA': c = 7.5; H0, H1 = -0.5, 72.5; ax = 'x'
    elif kind == 'BB': c = 46.2; H0, H1 = -0.5, 15.5; ax = 'y'
    elif kind == 'CC': c = 17.0; H0, H1 = -0.5, 15.5; ax = 'y'
    else: c = 30.0; H0, H1 = -0.5, 15.5; ax = 'y'
    e = Elev(H0, H1, -2.6, 11.8, esc, pad=(2.2, 1.0, 2.6, 1.4))
    e.rect(H0 - 2, H1 + 2, -2.6, 0, fill='#efebe3')
    lw = e.mm(.15)
    # interiores (fundo) — ambientes atravessados pelo plano
    for r in R:
        x0, x1, y0, y1 = bbox(r['pts'])
        if ax == 'x' and not (x0 < c < x1): continue
        if ax == 'y' and not (y0 < c < y1): continue
        if r['pav'] == 'S' and r['id'] == 'S9': continue
        # trecho do polígono na linha de corte (aprox. bbox)
        segs = []
        if ax == 'x':
            ys = sorted(set(v for _, v in r['pts']))
            for a, b in zip(ys, ys[1:]):
                if pip(c, (a + b) / 2, r['pts']): segs.append((a, b))
        else:
            xs = sorted(set(v for v, _ in r['pts']))
            for a, b in zip(xs, xs[1:]):
                if pip((a + b) / 2, c, r['pts']): segs.append((a, b))
        zb = LAJE_T if r['pav'] == 'S' else 0
        longest = max(segs, key=lambda ab: ab[1] - ab[0]) if segs else None
        for a, b in segs:
            e.rect(a, b, zb, zb + r['h'], fill=SETOR[r['setor']]['c'], opacity='.55')
            if r['h'] < (3.55 if r['pav'] == 'T' and r['setor'] in ('social', 'qual', 'circ') and (5 <= c <= 20 or ax == 'y' and c < 20) else 99):
                e.rect(a, b, zb + r['h'], zb + r['h'] + 0.05, fill='#9c968a')       # forro
            lbl = WRAP_S.get(r['id'], r['nome'])
            if b - a > 1.3 and (a, b) == longest:
                e.text((a + b) / 2, zb + min(r['h'] - 0.35, 2.4), lbl.upper(), 1.7, weight=700, fill=GREEN)
    # equipamentos/mobiliário além do corte
    look = -1 if kind == 'AA' else 1
    def beyond(x0, x1, y0, y1):
        if ax == 'x': return (x1 <= c + 0.01) if look < 0 else (x0 >= c)
        return y0 >= c - 0.01
    def hz(x0, x1, y0, y1): return (y0, y1) if ax == 'x' else (x0, x1)
    roomsel = [r for r in R if (ax == 'x' and bbox(r['pts'])[0] < c < bbox(r['pts'])[1]) or (ax == 'y' and bbox(r['pts'])[2] < c < bbox(r['pts'])[3])]
    def in_cut_room(it_):
        cx, cy = (it_['x0'] + it_['x1']) / 2, (it_['y0'] + it_['y1']) / 2
        for r in roomsel:
            if r['pav'] == it_['pav'] and pip(cx, cy, r['pts']): return True
        return False
    for it_ in F:
        if it_['tipo'] in ('reserva', 'tubo') or it_['z1'] - it_['z0'] < 0.2: continue
        if not beyond(it_['x0'], it_['x1'], it_['y0'], it_['y1']) or not in_cut_room(it_): continue
        a, b = hz(it_['x0'], it_['x1'], it_['y0'], it_['y1'])
        e.rect(a, b, it_['z0'], it_['z1'], fill='#d9d0bf' if it_['tipo'] not in ('eq', 'torrador') else '#6f7a6b', stroke=INK, stroke_width=e.mm(.08), opacity='.9')
    # linha de rebeneficiamento além do corte
    if (ax == 'x' and look < 0) or (ax == 'y' and c > 42):
        for el in E:
            if el['tipo'] in ('duto', 'tecnico'): continue
            if ax == 'y' and el['y1'] < c: continue
            a, b = hz(el['x0'], el['x1'], el['y0'], el['y1'])
            if el['tipo'] == 'moega':
                L_, Hc, Hp, d, tip = el['L'], el['Hc'], el['Hp'], el['d'], el['tip']; m = (a + b) / 2
                e.poly([(a, tip + Hc + Hp), (b, tip + Hc + Hp), (b, tip + Hc), (m + d / 2, tip), (m - d / 2, tip), (a, tip + Hc)], fill=CL['moega'], stroke=CL['mline'], stroke_width=e.mm(.15))
                e.rect(m - d / 2, m + d / 2, tip - NECK, tip, fill=GOLD)
            elif el['tipo'] == 'maquina': e.rect(a, b, el['z0'], el['z1'], fill=CL['maq'], rx=e.mm(.5))
            elif el['tipo'] == 'elevador': e.rect(a, b, el['z0'], el['z1'], fill=CL['elev'])
            elif el['tipo'] == 'plataforma':
                e.rect(a, b, el['z0'], el['z1'], fill=CL['plat'])
                e.line(a, el['z1'] + 1.1, b, el['z1'] + 1.1, stroke='#e3b500', stroke_width=e.mm(.2))
            elif el['tipo'] == 'portico':
                e.raw(f'<path d="M{e.H(a):.1f},{e.Z(0):.1f} V{e.Z(el["z1"]):.1f} H{e.H(b):.1f} V{e.Z(0):.1f}" fill="none" stroke="#2f5d8a" stroke-width="{e.mm(.25):.1f}"/>')
            elif el['tipo'] == 'ensaque': e.rect(a, b, 0, 0.95, fill=CL['ens'], stroke='#c9a25e', stroke_width=e.mm(.08))
            if el['z0'] < 0:
                e.rect(a - 0.2, b + 0.2, el['z0'] - 0.1, 0, fill='#fff', stroke=DIM, stroke_width=e.mm(.1), stroke_dasharray=f'{e.mm(.8)} {e.mm(.5)}')
        if ax == 'y':
            for p in PAL:
                if p['y0'] >= c and p['y0'] < c + 1.2: e.rect(p['x0'], p['x1'], 0, 2.0, fill='#e6dcc6', stroke='#a8946a', stroke_width=e.mm(.08))
    # lajes, coberturas e platibandas
    for b in BLOCOS:
        if ax == 'x' and not (b['x0'] < c < b['x1']): continue
        if ax == 'y' and not (b['y0'] < c < b['y1']): continue
        a, bb = (b['y0'], b['y1']) if ax == 'x' else (b['x0'], b['x1'])
        if b['k'] == 'galpao':
            # tesouras (vista) e telha com 5 % para as calhas laterais
            if ax == 'y':
                e.poly([(a, GALPAO_BEIRAL), ((a + bb) / 2, GALPAO_BEIRAL + 0.4), (bb, GALPAO_BEIRAL)], fill='none', stroke=INK, stroke_width=e.mm(.35))
                e.line(a, GALPAO_LIVRE, bb, GALPAO_LIVRE, stroke=INK, stroke_width=e.mm(.25))
                n = 10
                for i in range(n + 1):
                    hh = a + i * (bb - a) / n
                    ztop = GALPAO_BEIRAL + 0.4 * (1 - abs(hh - (a + bb) / 2) / ((bb - a) / 2))
                    e.line(hh, GALPAO_LIVRE, hh, ztop, stroke=INK, stroke_width=e.mm(.12))
                    if i < n:
                        h2 = a + (i + 1) * (bb - a) / n; z2 = GALPAO_BEIRAL + 0.4 * (1 - abs(h2 - (a + bb) / 2) / ((bb - a) / 2))
                        e.line(hh, GALPAO_LIVRE, h2, z2, stroke=INK, stroke_width=e.mm(.1)) if i < n / 2 else e.line(hh, ztop, h2, GALPAO_LIVRE, stroke=INK, stroke_width=e.mm(.1))
                for hh in (a + 0.15, bb - 0.15):
                    e.rect(hh - 0.15, hh + 0.15, 0, GALPAO_BEIRAL, fill='#5c6560')
                e.rect(a, a + 0.25, 0, b['plat'], fill=POCHE); e.rect(bb - 0.25, bb, 0, b['plat'], fill=POCHE)
                e.text((a + bb) / 2, GALPAO_LIVRE - 0.35, f'banzo inferior das tesouras +{br(GALPAO_LIVRE)} (pé-direito livre)', 1.7, fill=INK)
            else:
                e.rect(a, bb, GALPAO_BEIRAL + 0.2, GALPAO_BEIRAL + 0.4, fill='#7d837c')
                e.line(a, GALPAO_LIVRE, bb, GALPAO_LIVRE, stroke=INK, stroke_width=e.mm(.2), stroke_dasharray=f'{e.mm(2)} {e.mm(1)}')
                for yy in [a + i * (bb - a) / 4 for i in range(5)]:
                    e.rect(yy - 0.15, yy + 0.15, GALPAO_LIVRE, GALPAO_BEIRAL + 0.2, fill='#5c6560', opacity='.7')
                e.rect(bb - 0.25, bb, 0, b['plat'], fill=POCHE)
                e.rect(a, a + 0.12, GALPAO_BEIRAL - 2.6, b['plat'], fill=POCHE)
        elif b['k'] == 'torra':
            e.rect(a, bb, b['z'] - 0.35, b['z'], fill='#7d837c')        # cobertura metálica termoacústica
            if ax == 'y': e.rect(a, a + 0.25, 0, b['plat'], fill=POCHE); e.rect(bb - 0.25, bb, 0, b['plat'], fill=POCHE)
            else: e.rect(a - 0.125, a + 0.125, b['z'], b['plat'], fill=POCHE)
        elif b['k'] in ('social', 'torre'):
            if b['k'] == 'social':
                e.rect(a, bb, LAJE_T - 0.25, LAJE_T, fill=POCHE)
                e.rect(6.8 if (ax == 'y' and 13 < c < 20) else a, bb, b['z'] - 0.22, b['z'], fill=POCHE)
                e.rect(a, a + 0.15, b['z'], b['plat'], fill=POCHE); e.rect(bb - 0.15, bb, b['z'], b['plat'], fill=POCHE)
            else:
                e.rect(a, bb, b['z'] - 0.2, b['z'], fill=POCHE)
                e.rect(a + 0.3, bb - 0.3, b['z'], b['z'] + 1.6, fill='#e2ddd3', stroke=INK, stroke_width=lw)
                e.text((a + bb) / 2, b['z'] + 0.7, 'caixa d’água', 1.5, fill=DIM)
        elif b['k'] == 'link':
            e.rect(a, bb, b['z'] - 0.2, b['z'], fill=POCHE)
    if ax == 'x' and MARQUISE['x0'] < c < MARQUISE['x1']:
        e.rect(MARQUISE['y0'], MARQUISE['y1'], MARQUISE['z'], MARQUISE['z'] + 0.3, fill='#1f2a1d')
        e.line(MARQUISE['y1'], MARQUISE['z'] + 0.3, 63, 9.3, stroke=INK, stroke_width=e.mm(.15))
        e.text(66, MARQUISE['z'] + 0.6, 'marquise atirantada +5,60', 1.6, fill=DIM)
    # terraço: pergolado
    if (ax == 'y' and 13 < c < 20) or (ax == 'x' and c < 6.8):
        a, bb = (0, 6.8) if ax == 'y' else (13, 20)
        e.rect(a, bb, LAJE_T + 2.8, LAJE_T + 2.95, fill=MAT['madeira'])
    # paredes cortadas
    for pav in ('T', 'S'):
        zb = LAJE_T if pav == 'S' else 0
        for w in W[pav]:
            if ax == 'x' and w['o'] == 'h' and w['a'] < c < w['b']: pos = w['c']
            elif ax == 'y' and w['o'] == 'v' and w['a'] < c < w['b']: pos = w['c']
            else: continue
            top = wall_top(w)
            if pav == 'T' and 5 <= (w['c'] if ax == 'x' else c) <= 20 and (ax == 'y' or True) and top == LAJE_T: top = LAJE_T - 0.25
            if pav == 'S': top = LAJE_T + 3.0 - 0.22
            t = w['t']
            ops = [o for o in O if o['pav'] == pav and o['o'] == w['o'] and abs(o['c'] - w['c']) < 1e-6 and o['a0'] < c < o['a1']]
            if ops:
                o = ops[0]
                if o['sill'] > 0: e.rect(pos - t / 2, pos + t / 2, zb, zb + o['sill'], fill=POCHE)
                e.rect(pos - t / 2, pos + t / 2, zb + o['head'], zb + top - (zb if pav == 'S' else 0) if pav == 'T' else top, fill=POCHE)
                if o['tipo'] in ('janela', 'pele', 'alta', 'balcao'):
                    e.rect(pos - 0.03, pos + 0.03, zb + o['sill'], zb + o['head'], fill='#3f6f8a')
            else:
                e.rect(pos - t / 2, pos + t / 2, zb, top if pav == 'T' else top, fill=POCHE)
    if ax == 'y' and 13 < c < 20:
        e.rect(0, 0.15, LAJE_T, LAJE_T + 1.1, fill=POCHE)
    # piso e fundações (indicativo)
    e.line(H0 - 1, 0, H1 + 1, 0, stroke=INK, stroke_width=e.mm(.35))
    for b in BLOCOS:
        if b['k'] in ('torre', 'link'): continue
        if ax == 'x' and not (b['x0'] < c < b['x1']): continue
        if ax == 'y' and not (b['y0'] < c < b['y1']): continue
        a, bb = (b['y0'], b['y1']) if ax == 'x' else (b['x0'], b['x1'])
        e.rect(a, bb, -0.15 if b['k'] != 'galpao' else -0.2, 0, fill='#a9a397')
    # poços dos elevadores (corte AA olha para a linha)
    # níveis
    hp = H1 + 0.9
    lv = [(0, '±0,00'), (LAJE_T, f'+{br(LAJE_T)}'), (6.8, '+6,80'), (GALPAO_LIVRE, f'+{br(GALPAO_LIVRE)}'), (10.5, '+10,50')]
    if kind in ('CC',): lv = [(0, '±0,00'), (3.2, '+3,20 forro'), (LAJE_T, f'+{br(LAJE_T)}'), (6.8, '+6,80'), (7.6, '+7,60')]
    if kind == 'DD': lv = [(0, '±0,00'), (3.2, '+3,20 forro'), (6.0, '+6,00'), (7.0, '+7,00')]
    if kind == 'BB': lv = [(Z['pit_E3'], f'{br(Z["pit_E3"])} poço E3'), (0, '±0,00'), (2.0, '+2,00 plataforma'), (Z['E3_top'], f'+{br(Z["E3_top"])} topo E3'), (GALPAO_LIVRE, f'+{br(GALPAO_LIVRE)}'), (10.5, '+10,50')]
    for z, t in lv:
        e.line(hp - 0.3, z, hp + 0.3, z, stroke=INK, stroke_width=e.mm(.15))
        e.poly([(hp, z), (hp - 0.12 * esc / 100, z + 0.2 * esc / 100), (hp + 0.12 * esc / 100, z + 0.2 * esc / 100)], fill=INK)
        e.text(hp + 0.4, z + 0.06 * esc / 100, t, 1.8, anchor='start')
    return e

WRAP_S = {'01': 'Hall', '04': 'Prova', '06': 'Circ.', '07': 'WC', '08': 'WC', '09': 'Copa', '12': 'Passarela', '16': 'Corredor técnico', '22': 'Antec.',
          '25': 'Galpão de rebeneficiamento', 'S2': 'Estar', 'S5': 'Circ.', 'S7': 'Suíte 2', '15': 'Torrefação', '18': 'Envase', '17': 'Expedição',
          '19': 'Descanso', '13': 'Lab. CQ', '14': 'Refeitório', '05': 'Amostras', '02': 'Café', '03': 'Escritório'}
