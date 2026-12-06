"""Implantação, cobertura, setorização, fluxogramas e corte da linha."""
from model import *
from draw import Sheet, br, K, INK, POCHE, DIM, GOLD, GREEN, SALVIA, draw_ext, north, scalebar, section_mark, CL, draw_walls, label_rooms, dim_chain_h, dim_chain_v
from draw2 import Elev, person, MAT
from calc import cap

FLOW = {
    'vis': ('#B98543', 'Clientes, compradores e fornecedores (social)'),
    'mor': ('#7a5c93', 'Moradores (acesso privativo)'),
    'fun': ('#2f6f9a', 'Funcionários'),
    'bru': ('#6b4a2f', 'Café bruto (recebimento)'),
    'pro': ('#3f7a3a', 'Café rebeneficiado (expedição)'),
    'ver': ('#c46a2b', 'Café verde para a torra'),
    'aca': ('#a33b2b', 'Produto acabado Ornatto'),
}
FLOWS = [
    ('vis', [(4.7, -2.5), (4.7, 3.0), (5.5, 4.6), (5.5, 9.0), (5.8, 12.8), (5.8, 15.5)]),
    ('mor', [(1.1, -2.5), (1.1, 6.6), (0.7, 9.4), (2.1, 9.4), (2.1, 7.0)]),
    ('fun', [(13.9, -2.5), (13.9, 21.4), (8.6, 21.4), (7.5, 22.4), (7.5, 37.6), (8.8, 38.3)]),
    ('fun', [(14.0, 74.5), (14.0, 66.0), (12.8, 63.6), (12.8, 61.9), (9.0, 61.9), (7.5, 43.0), (7.5, 41.4)]),
    ('bru', [(7.7, 74.5), (7.7, 66.0), (7.0, 62.2), (4.6, 61.5)]),
    ('pro', [(9.6, 46.0), (6.9, 47.5), (6.9, 59.5), (8.4, 66.0), (8.4, 74.5)]),
    ('ver', [(9.2, 44.6), (5.8, 43.8), (5.8, 38.2), (4.6, 35.2), (2.6, 32.6)]),
    ('aca', [(11.0, 31.0), (11.2, 27.4), (12.0, 25.0), (13.8, 24.2), (13.9, 20.0), (13.9, 2.0), (11.6, 2.4)]),
]

def flow_path(s, pts, col, w=0.7, dash=None):
    d = ' '.join(f'{"M" if i == 0 else "L"}{s.X(y):.1f},{s.Y(x):.1f}' for i, (x, y) in enumerate(pts))
    da = f' stroke-dasharray="{dash}"' if dash else ''
    s.raw(f'<path d="{d}" fill="none" stroke="{col}" stroke-width="{s.mm(w):.1f}" stroke-linejoin="round" marker-end="url(#ar)" opacity=".92"{da}/>')

def streets(s, label=True):
    for (y0, y1, nm) in ((-11.0, -2.5, 'RUA A · principal'), (74.5, 83.0, 'RUA B · serviço')):
        s.rect(-8, 23, y0, y1, fill='#6b6e69')
        s.line(7.5, y0 + 0.5, 7.5, y1 - 0.5, stroke='#e9e4d6', stroke_width=s.mm(.3), stroke_dasharray=f'{s.mm(3)} {s.mm(2)}') if False else None
        mid = (y0 + y1) / 2
        s.line(-8, mid, 23, mid, stroke='#e9e4d6', stroke_width=s.mm(.3), stroke_dasharray=f'{s.mm(4)} {s.mm(3)}')
        if label: s.text(7.5, mid + 0.6, nm, 2.4, fill='#fff', weight=700, rot=-90)
    for (y0, y1) in ((-2.5, 0.0), (72.0, 74.5)):
        s.rect(-8, 23, y0, y1, fill='#dcd7cc')
    for x0, x1 in ((-8, 0), (15, 23)):
        s.rect(x0, x1, 0, 72, fill='#f3f1ec')
        s.line(x0, 36, x1, 36, stroke='#cfc9bd', stroke_width=s.mm(.15), stroke_dasharray=f'{s.mm(1)} {s.mm(1)}')
    s.text(-4, 18, 'lote vizinho', 2.0, fill='#a39d91', italic=True); s.text(19, 18, 'lote vizinho', 2.0, fill='#a39d91', italic=True)
    s.text(-4, 54, 'lote vizinho', 2.0, fill='#a39d91', italic=True); s.text(19, 54, 'lote vizinho', 2.0, fill='#a39d91', italic=True)

def roof_fill(s, mode='impl'):
    lw = s.mm(.15)
    col = {'social': '#d7d1c4', 'torre': '#2c3b29', 'link': '#cfd8da', 'torra': '#b9bdb6', 'galpao': '#8e978c'}
    for b in sorted(BLOCOS, key=lambda b: b['plat']):
        s.rect(b['x0'], b['x1'], b['y0'], b['y1'], fill=col[b['k']], stroke=INK, stroke_width=s.mm(.3))
        s.rect(b['x0'] + 0.15, b['x1'] - 0.15, b['y0'] + 0.15, b['y1'] - 0.15, fill='none', stroke=INK, stroke_width=lw)

def implantacao(esc=250, flows=True):
    s = Sheet(-11.5, 83.5, -8, 23, esc, pad=(0.5, 0.8, 0.5, 2.0))
    streets(s)
    draw_ext(s)
    roof_fill(s)
    s.rect(0, 6.8, 13.0, 20.0, fill='#c9b48f', stroke=INK, stroke_width=s.mm(.15))      # terraço (deck)
    lbl = [('social', 'BLOCO SOCIAL', '2 pav. · +7,60'), ('torra', 'TORRA · ENVASE · APOIO', '1 pav. · +7,00'), ('galpao', 'GALPÃO DE REBENEFICIAMENTO', 'PD livre 8,00 · +10,00')]
    for k, a, b in lbl:
        bl = next(x for x in BLOCOS if x['k'] == k)
        cx, cy = (bl['x0'] + bl['x1']) / 2, (bl['y0'] + bl['y1']) / 2
        if k == 'social': cx = 9.0
        s.text(cx - 0.4, cy, a, 2.6, weight=700, fill='#fff' if k == 'galpao' else GREEN)
        s.text(cx + 1.4, cy, b, 2.0, fill='#fff' if k == 'galpao' else INK)
    s.text(16.0 - 4.4, 21.5, 'pátio-jardim', 1.9, fill=GREEN, italic=True)
    if flows:
        for k, pts in FLOWS:
            col = FLOW[k][0]
            flow_path(s, pts, col, 0.6, dash=(f'{s.mm(1.6)} {s.mm(.8)}' if k in ('fun', 'mor') else None))
    # cotas do terreno e recuos
    dim_chain_h(s, [0, 5, 20, 23, 42, 63, 72], 24.5 - 0.0 if False else 22.0, txt_side=1, size=2.0)
    dim_chain_h(s, [0, 36, 72], 25.0 - 1.0, txt_side=1, size=2.2)
    dim_chain_v(s, [0, 12.8, 15], -11.5 + 0.0 + 1.0, size=2.0)
    s.text(16.4, 18, 'LOTE A — 15 × 36 m', 2.0, fill=DIM, weight=600); s.text(16.4, 54, 'LOTE B — 15 × 36 m', 2.0, fill=DIM, weight=600)
    north(s, 21.0, -9.0, 9)
    scalebar(s, 21.0, 60.0, 10)
    return s

def cobertura(esc=200):
    s = Sheet(-1.0, 73.0, -1.0, 16.0, esc, pad=(1.5, 1.0, 1.5, 2.6))
    s.rect(0, 15, 0, 72, fill='#f6f4ef', stroke='#a33b2b', stroke_width=s.mm(.2), stroke_dasharray=f'{s.mm(5)} {s.mm(1)} {s.mm(.6)} {s.mm(1)}')
    draw_ext(s)
    roof_fill(s)
    lw = s.mm(.15)
    # galpão: 2 águas, cumeeira em x = 7,5, calhas junto às platibandas laterais
    s.line(7.5, 42.2, 7.5, 62.8, stroke=INK, stroke_width=s.mm(.35))
    for x0, x1 in ((0.15, 0.75), (14.25, 14.85)):
        s.rect(x0, x1, 42.15, 62.85, fill='#c9d6dc', stroke=INK, stroke_width=lw)
    for yy in (46.5, 52.5, 58.5):
        s.rect(1.0, 6.9, yy, yy + 1.0, fill='#e8f1f3', stroke=INK, stroke_width=lw); s.rect(8.1, 14.0, yy, yy + 1.0, fill='#e8f1f3', stroke=INK, stroke_width=lw)
    for yy in (44.0, 49.5, 55.5, 61.0):
        s.raw(f'<circle cx="{s.X(yy):.1f}" cy="{s.Y(7.5):.1f}" r="{0.35*K:.1f}" fill="#d0d0c8" stroke="{INK}" stroke-width="{lw:.1f}"/>')
    for (xa, xb, d) in ((7.4, 1.0, -1), (7.6, 14.0, 1)):
        s.raw(f'<line x1="{s.X(52):.1f}" y1="{s.Y(xa):.1f}" x2="{s.X(52):.1f}" y2="{s.Y(xb):.1f}" stroke="{INK}" stroke-width="{s.mm(.25):.1f}" marker-end="url(#ar)"/>')
    s.text(4.2, 50.2, 'telha termoacústica i = 5 %', 1.9, fill='#fff', weight=600); s.text(10.9, 50.2, 'telha termoacústica i = 5 %', 1.9, fill='#fff', weight=600)
    s.text(1.4, 56.5, 'calha + condutores', 1.6, fill=INK); s.text(13.7, 56.5, 'calha + condutores', 1.6, fill=INK)
    s.rect(8.2, 14.0, 43.0, 46.2, fill='none', stroke=GOLD, stroke_width=s.mm(.3), stroke_dasharray=f'{s.mm(1.5)} {s.mm(.8)}')
    s.text(9.8, 44.6, 'área para fotovoltaico', 1.7, fill=GOLD, weight=600); s.text(10.6, 44.6, '(opcional, água leste)', 1.6, fill=GOLD)
    # bloco torra: água única para leste (calha na divisa leste interna à platibanda)
    s.rect(14.25, 14.85, 23.15, 41.85, fill='#c9d6dc', stroke=INK, stroke_width=lw)
    for yy in (28, 34, 40):
        s.raw(f'<line x1="{s.X(yy):.1f}" y1="{s.Y(1.0):.1f}" x2="{s.X(yy):.1f}" y2="{s.Y(13.5):.1f}" stroke="{INK}" stroke-width="{s.mm(.25):.1f}" marker-end="url(#ar)"/>')
    s.text(7.0, 31.0, 'telha termoacústica i = 5 %', 1.9, fill=INK, weight=600)
    s.raw(f'<circle cx="{s.X(32.4):.1f}" cy="{s.Y(4.7):.1f}" r="{0.3*K:.1f}" fill="#555" stroke="{INK}"/>')
    s.text(3.8, 32.4, 'chaminé', 1.7, fill=INK, weight=600)
    for (xx, yy) in ((2.0, 29.0), (2.0, 35.0), (11.5, 29.0), (11.5, 34.5)):
        s.raw(f'<circle cx="{s.X(yy):.1f}" cy="{s.Y(xx):.1f}" r="{0.3*K:.1f}" fill="#d0d0c8" stroke="{INK}" stroke-width="{lw:.1f}"/>')
    s.text(1.3, 29.0, 'exaustor', 1.5, fill=INK); s.text(10.8, 29.0, 'exaustor', 1.5, fill=INK)
    # social: laje impermeabilizada, condensadoras
    s.rect(8.0, 12.4, 6.0, 9.6, fill='#e9e6df', stroke=INK, stroke_width=lw, stroke_dasharray=f'{s.mm(1)} {s.mm(.6)}')
    s.text(10.2, 7.8, 'condensadoras (AC)', 1.6, fill=INK)
    s.text(4.5, 12.0, 'laje impermeabilizada', 1.9, fill=INK, weight=600); s.text(5.3, 12.0, 'i = 1 % · ralos', 1.6, fill=INK)
    s.text(1.4, 7.6, 'caixa d’água', 1.6, fill='#fff'); s.text(2.0, 7.6, '+8,60', 1.6, fill='#fff')
    s.text(3.4, 16.5, 'pergolado de madeira', 1.7, fill=INK, weight=600); s.text(4.2, 16.5, '(terraço da residência)', 1.6, fill=INK)
    for k in range(8):
        yy = 13.4 + k * 0.85
        s.line(0.1, yy, 6.7, yy, stroke='#8a6440', stroke_width=s.mm(.2))
    for b in BLOCOS:
        s.text(b['x1'] - 0.5, (b['y0'] + b['y1']) / 2 if b['k'] != 'torre' else 7.6, f'+{br(b["plat"])}' if b['k'] != 'torre' else '', 1.8, fill=INK, weight=700)
    dim_chain_h(s, [0, 5, 20, 23, 42, 63, 72], -0.6, size=1.8)
    dim_chain_v(s, [0, 12.8, 15], -0.6, size=1.8)
    north(s, 14.8, 70.0, 8)
    return s

# ------------------------------------------------------------------------------------------- setorização (diagrama)
def setorizacao(esc=300):
    s = Sheet(-1.0, 73.0, -1.0, 16.0, esc, pad=(1.0, 0.6, 1.0, 1.0))
    s.rect(0, 15, 0, 72, fill='#fbfaf7', stroke='#a33b2b', stroke_width=s.mm(.2), stroke_dasharray=f'{s.mm(4)} {s.mm(1)}')
    zones = [((0, 12.8, 5, 13.6), 'social', '3 · Administrativo e comercial'), ((0, 6.8, 13.6, 20), 'qual', '4 · Qualidade'),
             ((8.2, 12.8, 13.6, 20), 'social', ''), ((0, 6.8, 27, 42), 'torra', '2a · Torra'), ((8.2, 15, 23, 37), 'envase', '2b · Envase'),
             ((0, 6.8, 23, 27), 'qual', ''), ((8.2, 15, 37, 42), 'apoio', 'Apoio'), ((0, 15, 42, 63), 'rebenef', '1 · Rebeneficiamento'),
             ((6.8, 8.2, 13.6, 42), 'circ', '')]
    for (x0, x1, y0, y1), k, t in zones:
        s.rect(x0, x1, y0, y1, fill=SETOR[k]['c'], stroke='#fff', stroke_width=s.mm(.4))
        if t: s.text((x0 + x1) / 2 + 0.4, (y0 + y1) / 2, t, 2.0, weight=700, fill=GREEN)
    s.text(13.9, 11.5, 'passagem de serviço', 1.6, fill=DIM); s.text(7.5, 67.5, 'pátio de carga', 1.8, fill=DIM); s.text(2.5, 2.5, 'acesso social', 1.8, fill=DIM)
    s.text(-0.4, 12.5, '5 · Residência no 2º pavimento (sobre o bloco social)', 1.7, fill='#7a5c93', weight=600, anchor='middle')
    return s

# ------------------------------------------------------------------------------------------- fluxogramas
def fbox(o, x, y, w, h, t, sub=None, cls='eq'):
    fill = {'eq': '#253422', 'mo': '#e4e8de', 'el': '#B98543', 'io': '#f4efe4', 'cq': '#ffffff'}[cls]
    tc = '#fff' if cls in ('eq', 'el') else '#1d211c'
    st = '#253422' if cls != 'cq' else '#B98543'
    o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="{fill}" stroke="{st}" stroke-width="{1.4 if cls!="cq" else 1.6}"{" stroke-dasharray=\"5 3\"" if cls=="cq" else ""}/>')
    lines = t.split('|')
    yy = y + h / 2 - (len(lines) - 1) * 7 - (5 if sub else 0) + 4
    for i, ln in enumerate(lines):
        o.append(f'<text x="{x+w/2}" y="{yy+i*14}" text-anchor="middle" font-size="12" font-weight="700" fill="{tc}" font-family="Inter">{ln}</text>')
    if sub:
        o.append(f'<text x="{x+w/2}" y="{yy+len(lines)*14}" text-anchor="middle" font-size="10" fill="{tc if cls!="mo" else "#4b5a46"}" font-family="Inter" opacity=".9">{sub}</text>')
def farrow(o, pts, col='#6b6b6b', label=None, dash=False):
    d = ' '.join(f'{"M" if i == 0 else "L"}{x},{y}' for i, (x, y) in enumerate(pts))
    o.append(f'<path d="{d}" fill="none" stroke="{col}" stroke-width="1.8" marker-end="url(#fa)"{" stroke-dasharray=\"6 4\"" if dash else ""}/>')
    if label:
        (x1, y1), (x2, y2) = pts[-2], pts[-1]
        o.append(f'<text x="{(x1+x2)/2+4}" y="{(y1+y2)/2-5}" font-size="10" fill="{col}" font-family="Inter">{label}</text>')
FDEFS = '<defs><marker id="fa" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0,0 L10,5 L0,10 z" fill="#6b6b6b"/></marker></defs>'

def fluxo_rebenef():
    o = []
    W_, H_ = 1500, 560
    bw, bh = 150, 62
    row1 = 60; row2 = 250; row3 = 430
    xs = [20 + i * 182 for i in range(8)]
    fbox(o, xs[0], row1, bw, bh, 'Recebimento|Rua B', 'caminhão no pátio coberto', 'io')
    fbox(o, xs[1], row1, bw, bh, 'Moega 1', f'30 sc · grade +1,00', 'mo')
    fbox(o, xs[2], row1, bw, bh, 'Elevador E1', f'≈ {br(cap["elev_rec"],1)} t/h projeto', 'el')
    fbox(o, xs[3], row1, bw, bh, 'Catador de|pedras', 'Pinhalense', 'eq')
    fbox(o, xs[4], row1, bw, bh, 'Classificadora|de peneiras', 'Pinhalense', 'eq')
    fbox(o, xs[5], row1, bw, bh, 'Elevador E2', '', 'el')
    fbox(o, xs[6], row1, bw, bh, 'Moega 2', '20 sc · pulmão', 'mo')
    fbox(o, xs[7], row1, bw, bh, 'Mesa|densimétrica', 'Pinhalense', 'eq')
    for i in range(7):
        farrow(o, [(xs[i] + bw, row1 + bh / 2), (xs[i + 1] - 4, row1 + bh / 2)])
    fbox(o, xs[4], row1 + 110, bw, 50, 'Frações de peneira', 'ensaque / estoque', 'io')
    farrow(o, [(xs[4] + bw / 2, row1 + bh), (xs[4] + bw / 2, row1 + 106)], dash=True)
    fbox(o, xs[7], row1 + 110, bw, 50, 'Leves e médios', 'ensaque (subproduto)', 'io')
    farrow(o, [(xs[7] + bw / 2, row1 + bh), (xs[7] + bw / 2, row1 + 106)], dash=True)
    # linha 2 (volta)
    xs2 = list(reversed(xs))
    fbox(o, xs2[0], row2, bw, bh, 'Moega 3', '25 sc · pulmão principal', 'mo')
    farrow(o, [(xs[7] + bw * 0.8, row1 + bh), (xs[7] + bw * 0.8, row1 + 90), (xs[7] + bw + 12, row1 + 90), (xs[7] + bw + 12, row2 + bh / 2), (xs2[0] + bw + 2, row2 + bh / 2)])
    fbox(o, xs2[1], row2, bw, bh, 'Elevador E3', 'nível em M4 comanda', 'el')
    fbox(o, xs2[2], row2, bw, bh, 'Moega 4', '6 sc · carga da Satake', 'mo')
    fbox(o, xs2[3], row2, bw, bh, 'Selecionadora|Satake', f'{br(cap["Q_sat"],0)} sc/h nominal', 'eq')
    for i in range(3):
        farrow(o, [(xs2[i], row2 + bh / 2), (xs2[i + 1] + bw + 4, row2 + bh / 2)])
    fbox(o, xs2[4], row2 - 45, bw, bh, 'Moega 5A', 'aceito · 10 sc', 'mo')
    fbox(o, xs2[4], row2 + 50, bw, bh, 'Moega 5B', 'rejeito · 6 sc', 'mo')
    farrow(o, [(xs2[3], row2 + bh / 2), (xs2[3] - 16, row2 + bh / 2), (xs2[3] - 16, row2 - 14), (xs2[4] + bw + 2, row2 - 14)])
    farrow(o, [(xs2[3] - 16, row2 + bh / 2), (xs2[3] - 16, row2 + 81), (xs2[4] + bw + 2, row2 + 81)])
    fbox(o, xs2[5], row2 - 45, bw, bh, 'Ensaque|c/ balança', 'aprovado', 'io')
    farrow(o, [(xs2[4], row2 - 14), (xs2[5] + bw + 2, row2 - 14)])
    fbox(o, xs2[5], row2 + 50, bw, bh, 'Ensaque rejeito', 'repasse em campanha', 'io')
    farrow(o, [(xs2[4], row2 + 81), (xs2[5] + bw + 2, row2 + 81)])
    fbox(o, xs2[6], row2 - 45, bw, bh, 'Estoque de|café aprovado', '16 posições de palete', 'io')
    farrow(o, [(xs2[5], row2 - 14), (xs2[6] + bw + 2, row2 - 14)])
    fbox(o, xs2[7], row2 - 100, bw, bh, 'Expedição', 'Rua B (caminhão)', 'io')
    fbox(o, xs2[7], row2 + 10, bw, bh, 'Transferência|→ TORRA', 'antecâmara c/ portas rápidas', 'io')
    farrow(o, [(xs2[6], row2 - 14), (xs2[6] - 16, row2 - 14), (xs2[6] - 16, row2 - 69), (xs2[7] + bw + 2, row2 - 69)])
    farrow(o, [(xs2[6] - 16, row2 - 14), (xs2[6] - 16, row2 + 41), (xs2[7] + bw + 2, row2 + 41)])
    # aspiração
    fbox(o, 20, row3, 520, 64, 'Aspiração de pó: captores no catador, peneiras, mesa, pés e cabeças dos elevadores', 'duto no alto da parede oeste → filtro de mangas externo (pátio Rua B) · ver segurança contra poeiras', 'cq')
    fbox(o, 560, row3, 430, 64, 'Pontos de amostragem (CQ)', 'M1 (entrada) · após peneiras · após densimétrica · M5A (aceito)', 'cq')
    fbox(o, 1010, row3, 470, 64, f'Capacidade: Satake {br(cap["Q_sat"],0)} sc/h nominal · ≈ {br(cap["Q_sat_op"],0)} sc/h operacional', f'densimétrica alimentada a ≈ {br(cap["Q_dens"],1)} sc/h · catador/peneiras ≈ {br(cap["Q_pen"],0)} sc/h (projeto)', 'cq')
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W_} {H_}" width="100%">{FDEFS}{"".join(o)}</svg>'

def fluxo_torra():
    o = []
    W_, H_ = 1500, 560
    bw, bh = 150, 62
    r1, r2 = 60, 260
    xs = [20 + i * 182 for i in range(8)]
    seq1 = [('Café verde|aprovado', 'vem do galpão (transferência)', 'io'), ('Estoque de|verde (torra)', '≈ 6 paletes · ≈ 90 sc', 'io'),
            ('Carregador|a vácuo', 'pesagem da batelada', 'el'), ('Torrador', 'capacidade: ver opções', 'eq'), ('Resfriador', 'integrado ao torrador', 'eq'),
            ('Destonador', 'opcional (grãos)', 'mo'), ('Transporte|a vácuo', 'cruza o corredor por cima', 'el'), ('Silos de|descanso', 'desgaseificação', 'mo')]
    for i, (t, sub, c) in enumerate(seq1):
        fbox(o, xs[i], r1, bw, bh, t, sub, c)
        if i: farrow(o, [(xs[i - 1] + bw, r1 + bh / 2), (xs[i] - 4, r1 + bh / 2)])
    fbox(o, xs[3], r1 + 105, bw, 52, 'Exaustão + ciclone', 'película → coleta e descarte', 'cq')
    farrow(o, [(xs[3] + bw / 2, r1 + bh), (xs[3] + bw / 2, r1 + 101)], dash=True)
    fbox(o, xs[5], r1 + 105, bw, 52, 'Lab. CQ da torra', 'cor · umidade · prova', 'cq')
    farrow(o, [(xs[4] + bw / 2, r1 + bh), (xs[4] + bw / 2, r1 + 85), (xs[5] + bw / 2, r1 + 85), (xs[5] + bw / 2, r1 + 101)], dash=True)
    seq2 = [('Grãos', 'direto para o envase', 'io'), ('Moagem', 'moedores industriais', 'eq'), ('Dosagem|e pesagem', '250 g · 500 g · 1 kg', 'eq'),
            ('Selagem', 'embalagem com válvula', 'eq'), ('Codificação', 'lote e validade', 'eq'), ('Conferência', 'de peso (checkweigher)', 'eq'),
            ('Rotulagem e|encaixotamento', 'kits e presentes', 'io'), ('Produto|acabado', 'expedição pela Rua A', 'io')]
    xs2 = list(reversed(xs))
    fbox(o, xs2[0], r2 - 55, bw, 50, seq2[0][0], seq2[0][1], 'io')
    fbox(o, xs2[0], r2 + 30, bw, bh, seq2[1][0], seq2[1][1], 'eq')
    farrow(o, [(xs[7] + bw * 0.35, r1 + bh), (xs[7] + bw * 0.35, r2 - 59)])
    farrow(o, [(xs[7] + bw * 0.85, r1 + bh), (xs[7] + bw * 0.85, r1 + 100), (xs[7] + bw + 12, r1 + 100), (xs[7] + bw + 12, r2 + 60), (xs[7] + bw + 2, r2 + 60)])
    fbox(o, xs2[1], r2, bw, bh, seq2[2][0], seq2[2][1], 'eq')
    farrow(o, [(xs2[0], r2 - 30), (xs2[0] - 12, r2 - 30), (xs2[0] - 12, r2 + 25), (xs2[1] + bw + 2, r2 + 25)])
    farrow(o, [(xs2[0], r2 + 60), (xs2[0] - 12, r2 + 60), (xs2[0] - 12, r2 + 40), (xs2[1] + bw + 2, r2 + 40)])
    for i in range(2, 7):
        t, sub, c = seq2[i + 1]
        fbox(o, xs2[i], r2, bw, bh, t, sub, c)
        farrow(o, [(xs2[i - 1], r2 + bh / 2), (xs2[i] + bw + 4, r2 + bh / 2)])
    fbox(o, xs2[5], r2 + 110, bw * 2 + 32, 52, 'Embalagens especiais e kits', 'seladora a vácuo · mesa de montagem', 'cq')
    fbox(o, 20, 450, 700, 64, 'Separação física: torra e envase em salas próprias, corredor técnico limpo entre elas,', 'antecâmara + portas rápidas para o galpão; envase com forro, pressão positiva e controle de umidade', 'cq')
    fbox(o, 740, 450, 740, 64, 'Crescimento sem reforma: posição reservada para 2º torrador, 2º moedor,', 'linha de envase em U com espaço para uma envasadora automática futura', 'cq')
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W_} {H_}" width="100%">{FDEFS}{"".join(o)}</svg>'

# ------------------------------------------------------------------------------------------- corte pela linha (elevadores e moegas)
def corte_linha(esc=75):
    e = Elev(42.0, 63.0, -2.8, 10.8, esc, pad=(1.8, 0.6, 2.4, 1.6))
    e.rect(41, 64, -2.8, 0, fill='#efebe3')
    e.rect(42.0, 63.0, GALPAO_BEIRAL + 0.2, GALPAO_BEIRAL + 0.4, fill='#7d837c')
    e.line(42.0, GALPAO_LIVRE, 63.0, GALPAO_LIVRE, stroke=INK, stroke_width=e.mm(.25), stroke_dasharray=f'{e.mm(2)} {e.mm(1)}')
    e.text(47.0, GALPAO_LIVRE + 0.2, f'banzo inferior das tesouras +{br(GALPAO_LIVRE)} — pé-direito livre', 1.8, fill=INK)
    for yy in [42 + i * 21 / 4 for i in range(5)]:
        e.rect(yy - 0.15, yy + 0.15, GALPAO_LIVRE, GALPAO_BEIRAL + 0.2, fill='#5c6560', opacity='.6')
    e.rect(41.8, 42.05, 0, 10.5, fill=POCHE); e.rect(62.95, 63.2, 0, 10.5, fill=POCHE)
    e.rect(62.95, 63.2, 0, 5.0, fill='#fff', stroke=DIM, stroke_width=e.mm(.1))
    e.text(63.6, 2.5, 'portão', 1.7, anchor='start', fill=DIM)
    for el in E:
        if el['tipo'] in ('duto', 'tecnico'): continue
        a, b = el['y0'], el['y1']
        if el['z0'] < 0:
            e.rect(a - 0.25, b + 0.25, el['z0'] - 0.15, 0, fill='#fff', stroke=DIM, stroke_width=e.mm(.12), stroke_dasharray=f'{e.mm(.8)} {e.mm(.5)}')
        if el['tipo'] == 'moega':
            L_, Hc, Hp, d, tip = el['L'], el['Hc'], el['Hp'], el['d'], el['tip']; m = (a + b) / 2
            e.poly([(a, tip + Hc + Hp), (b, tip + Hc + Hp), (b, tip + Hc), (m + d / 2, tip), (m - d / 2, tip), (a, tip + Hc)], fill=CL['moega'], stroke=CL['mline'], stroke_width=e.mm(.2))
            e.rect(m - d / 2, m + d / 2, tip - NECK, tip, fill=GOLD)
            e.text(m, tip + Hc + Hp - 0.35 if Hc + Hp > 0.9 else tip + Hc + 0.1, el['key'], 2.0 if Hc + Hp > 0.9 else 1.6, weight=700, fill=GREEN)
            e.text(m, tip + Hc + Hp + COL + 0.15, f'+{br(tip+Hc+Hp+COL)}', 1.6, fill=DIM)
        elif el['tipo'] == 'maquina':
            e.rect(a, b, el['z0'], el['z1'], fill=CL['maq'], rx=e.mm(.6))
            if el['z0'] > 0.05: e.rect(a + 0.1, b - 0.1, 0, el['z0'], fill='none', stroke=CL['maq'], stroke_width=e.mm(.12), stroke_dasharray=f'{e.mm(.6)} {e.mm(.4)}')
            e.text((a + b) / 2, el['z0'] + 0.5, NUM[el['key']], 2.0, fill='#fff', weight=700)
        elif el['tipo'] == 'elevador':
            e.rect(a, b, el['z0'], el['z1'], fill=CL['elev'])
            e.text((a + b) / 2, el['z1'] + 0.18, f'{el["key"]} +{br(el["z1"])}', 1.6, fill=INK, weight=700)
        elif el['tipo'] == 'plataforma':
            e.rect(a, b, el['z0'], el['z1'], fill=CL['plat'])
            for hh in (a + 0.05, b - 0.12): e.rect(hh, hh + 0.07, 0, el['z0'], fill=CL['plat'])
            e.raw(f'<path d="M{e.H(a):.1f},{e.Z(el["z1"]):.1f} V{e.Z(el["z1"]+1.1):.1f} H{e.H(b):.1f} V{e.Z(el["z1"]):.1f}" fill="none" stroke="#e3b500" stroke-width="{e.mm(.25):.1f}"/>')
            e.text(b + 0.1, el['z1'] - 0.1, f'+{br(el["z1"])}', 1.6, anchor='start', fill=DIM)
        elif el['tipo'] == 'portico':
            e.raw(f'<path d="M{e.H(a):.1f},{e.Z(0):.1f} V{e.Z(el["z1"]):.1f} H{e.H(b):.1f} V{e.Z(0):.1f}" fill="none" stroke="#2f5d8a" stroke-width="{e.mm(.3):.1f}"/>')
            e.rect(60.85, 61.95, Z['M1_top'] + 0.2, Z['M1_top'] + 1.4, fill='#f6f1e4', stroke='#b9a986', stroke_width=e.mm(.12), rx=e.mm(1))
            e.text(61.4, Z['M1_top'] + 0.7, 'big bag', 1.5, fill=DIM)
        elif el['tipo'] == 'ensaque':
            e.rect(a, b, 0, 0.95, fill=CL['ens'], stroke='#c9a25e', stroke_width=e.mm(.1))
    for _, (x1, y1, z1), (x2, y2, z2) in BICAS:
        e.line(y1, z1, y2, z2, stroke='#7a5b2e', stroke_width=e.mm(.45))
    gap = GALPAO_LIVRE - Z['E3_top']
    e.raw(f'<line x1="{e.H(46.0):.1f}" y1="{e.Z(Z["E3_top"]):.1f}" x2="{e.H(46.0):.1f}" y2="{e.Z(GALPAO_LIVRE):.1f}" stroke="#a33b2b" stroke-width="{e.mm(.2):.1f}"/>')
    e.text(45.9, (Z['E3_top'] + GALPAO_LIVRE) / 2, f'folga {br(gap)} m', 1.7, anchor='end', fill='#a33b2b', weight=600)
    for z, t in ((0, '±0,00'), (2.0, '+2,00'), (4.0, '+4,00'), (6.0, '+6,00'), (8.0, '+8,00'), (-2.0, '−2,00')):
        e.line(42.0 - 0.6, z, 42.0 - 0.2, z, stroke=INK, stroke_width=e.mm(.15)); e.text(42.0 - 0.7, z - 0.1, t, 1.6, anchor='end')
    e.line(41, 0, 64, 0, stroke=INK, stroke_width=e.mm(.35))
    e.text(52.5, -2.55, 'CORTE E-E — longitudinal pelo eixo da linha (x = 3,30 m), olhando para a divisa oeste · frente (torra) à esquerda, Rua B à direita', 1.8, fill=DIM)
    return e
