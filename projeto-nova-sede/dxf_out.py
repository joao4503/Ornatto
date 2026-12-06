import ezdxf, math
from ezdxf import units
from model import *
from draw import wall_pieces, br
doc = ezdxf.new('R2018', setup=True); doc.units = units.M
msp = doc.modelspace()
LAY = {'LOTE': 1, 'PAREDES': 7, 'ABERTURAS': 4, 'AMBIENTES': 30, 'MOBILIARIO': 8, 'EQUIP_TORRA_ENVASE': 32, 'LINHA_MAQUINAS': 3, 'LINHA_MOEGAS': 94,
       'LINHA_ELEVADORES': 40, 'LINHA_PLATAFORMAS': 8, 'ESTOQUE': 41, 'AREA_EXTERNA': 251, 'COTAS': 1, 'TEXTOS': 7, 'COBERTURA': 9}
for n, c in LAY.items(): doc.layers.add(n, color=c)
def rect(x0, y0, x1, y1, layer, ox=0):
    msp.add_lwpolyline([(x0 + ox, y0), (x1 + ox, y0), (x1 + ox, y1), (x0 + ox, y1)], close=True, dxfattribs={'layer': layer})
def text(t, x, y, h=0.2, layer='TEXTOS'):
    msp.add_text(t, height=h, dxfattribs={'layer': layer}).set_placement((x, y), align=ezdxf.enums.TextEntityAlignment.MIDDLE_CENTER)
def dim(p1, p2, base, angle=0):
    d = msp.add_linear_dim(base=base, p1=p1, p2=p2, angle=angle, dimstyle='EZDXF', override={'dimtxt': 0.25, 'dimasz': 0.15, 'dimdec': 2, 'dimdsep': ord(','), 'dimlfac': 1, 'dimzin': 0}, dxfattribs={'layer': 'COTAS'})
    d.render()
for pav, ox in (('T', 0.0), ('S', 25.0)):
    text('TÉRREO' if pav == 'T' else '2º PAVIMENTO (+3,80)', 7.5 + ox, -4.0, 0.6)
    rect(0, 0, 15, 72, 'LOTE', ox)
    for w in W[pav]:
        pieces, ops = wall_pieces(w)
        t = w['t']
        for a, b in pieces:
            if w['o'] == 'h': rect(a, w['c'] - t / 2, b, w['c'] + t / 2, 'PAREDES', ox)
            else: rect(w['c'] - t / 2, a, w['c'] + t / 2, b, 'PAREDES', ox)
        for o in ops:
            c, a0, a1 = o['c'], o['a0'], o['a1']
            P = (lambda u, v: (u + ox, c + v)) if o['o'] == 'h' else (lambda u, v: (c + v + ox, u))
            if o['tipo'] in ('porta', 'vidro', 'cf'):
                wd = a1 - a0; msp.add_line(P(a0, 0), P(a0, wd * o['sw']), dxfattribs={'layer': 'ABERTURAS'})
                msp.add_line(P(a0, wd * o['sw']), P(a1, 0), dxfattribs={'layer': 'ABERTURAS', 'linetype': 'DASHED'})
            else:
                msp.add_line(P(a0, 0), P(a1, 0), dxfattribs={'layer': 'ABERTURAS'})
    for r in R:
        if r['pav'] != pav: continue
        msp.add_lwpolyline([(x + ox, y) for x, y in r['pts']], close=True, dxfattribs={'layer': 'AMBIENTES'})
        cx, cy = centroid(r['pts'])
        text(f"{r['id']} {r['nome']}", cx + ox, cy + 0.2, 0.18, 'AMBIENTES'); text(f"{br(r['area'])} m²", cx + ox, cy - 0.15, 0.15, 'AMBIENTES')
    for it in F:
        if it['pav'] != pav: continue
        lay = 'EQUIP_TORRA_ENVASE' if 23 <= it['y0'] <= 42 else 'MOBILIARIO'
        rect(it['x0'], it['y0'], it['x1'], it['y1'], lay, ox)
        if it['n']: text(str(it['n']), (it['x0'] + it['x1']) / 2 + ox, (it['y0'] + it['y1']) / 2, 0.15, lay)
LL = {'maquina': 'LINHA_MAQUINAS', 'moega': 'LINHA_MOEGAS', 'elevador': 'LINHA_ELEVADORES', 'plataforma': 'LINHA_PLATAFORMAS', 'portico': 'LINHA_PLATAFORMAS',
      'ensaque': 'ESTOQUE', 'tecnico': 'LINHA_MAQUINAS', 'duto': 'LINHA_MAQUINAS'}
for e in E:
    rect(e['x0'], e['y0'], e['x1'], e['y1'], LL[e['tipo']])
    if e['tipo'] == 'moega':
        msp.add_line((e['x0'], e['y0']), (e['x1'], e['y1']), dxfattribs={'layer': 'LINHA_MOEGAS'}); msp.add_line((e['x1'], e['y0']), (e['x0'], e['y1']), dxfattribs={'layer': 'LINHA_MOEGAS'})
    if e['key'] in NUM: text(str(NUM[e['key']]), (e['x0'] + e['x1']) / 2, (e['y0'] + e['y1']) / 2, 0.2)
for p in PAL: rect(p['x0'], p['y0'], p['x1'], p['y1'], 'ESTOQUE')
for e in EXT: rect(e['x0'], e['y0'], e['x1'], e['y1'], 'AREA_EXTERNA')
rect(MARQUISE['x0'], MARQUISE['y0'], MARQUISE['x1'], MARQUISE['y1'], 'COBERTURA')
text('RUA A (principal)', 7.5, -2.0, 0.5); text('RUA B (serviço)', 7.5, 74.0, 0.5)
dim((0, 0), (15, 0), (0, -1.2)); dim((0, 0), (0, 72), (-1.5, 0), angle=90)
for a, b in zip([0, 5, 20, 23, 42, 63], [5, 20, 23, 42, 63, 72]): dim((15, a), (15, b), (16.5, 0), angle=90)
doc.saveas('out/Ornatto_Nova_Sede_Plantas.dxf')
print('ok')
