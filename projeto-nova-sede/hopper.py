from calc import ANG, FOLGA
def br(v, n=1):
    s = f'{v:,.{n}f}'
    return s.replace(',', 'X').replace('.', ',').replace('X', '.')
def hopper_svg(m):
    L, d, Hc, Hp = m['L'], m['d'], m['Hc'], m['Hp']
    neck, gate = 0.15, 0.06
    s = 120  # px por metro
    W, H = 760, 40 + (Hp + Hc + neck + gate) * s + 70
    def front(x0, y0, title, door=False):
        o = []
        X = lambda x: x0 + x * s
        Y = lambda y: y0 + y * s
        top, yb = 0, Hp
        yc = Hp + Hc
        lx = (L - d) / 2
        o.append(f'<polygon points="{X(0)},{Y(0)} {X(L)},{Y(0)} {X(L)},{Y(yb)} {X(L-lx)},{Y(yc)} {X(lx)},{Y(yc)} {X(0)},{Y(yb)}" class="steel"/>')
        o.append(f'<line x1="{X(0)}" y1="{Y(yb)}" x2="{X(L)}" y2="{Y(yb)}" class="thin"/>')
        o.append(f'<rect x="{X(lx)}" y="{Y(yc)}" width="{d*s}" height="{neck*s}" class="steel"/>')
        o.append(f'<rect x="{X(lx)-6}" y="{Y(yc+neck)}" width="{d*s+12}" height="{gate*s}" class="gate"/>')
        # nível máximo (10% de folga)
        o.append(f'<line x1="{X(0)}" y1="{Y(Hp*0.0+ (Hp*(1-1/FOLGA) if Hp>0 else 0))}" x2="{X(L)}" y2="{Y(Hp*(1-1/FOLGA) if Hp>0 else 0)}" class="lvl"/>')
        if door:
            o.append(f'<rect x="{X(L/2-0.15)}" y="{Y(yb+0.05)}" width="{0.30*s}" height="{0.22*s}" class="door"/>')
        # cotas
        o.append(dim_h(X(0), X(L), Y(0) - 16, f'{br(L*1000,0)}'))
        o.append(dim_v(X(L) + 18, Y(0), Y(yb), f'{br(Hp*1000,0)}'))
        o.append(dim_v(X(L) + 18, Y(yb), Y(yc), f'{br(Hc*1000,0)}'))
        o.append(dim_v(X(0) - 18, Y(0), Y(yc + neck + gate), f'{br((Hp+Hc+neck+gate)*1000,0)}', left=True))
        o.append(dim_h(X(lx), X(lx + d), Y(yc + neck + gate) + 16, f'{br(d*1000,0)}'))
        # ângulo
        o.append(f'<text x="{X(lx*0.45)+6}" y="{Y(yb+Hc*0.55)}" class="ang">{ANG:.0f}°</text>')
        o.append(f'<text x="{X(L/2)}" y="{Y(yc+neck+gate)+40}" class="vt">{title}</text>')
        return ''.join(o)
    def topv(x0, y0):
        X = lambda x: x0 + x * s
        Y = lambda y: y0 + y * s
        lx = (L - d) / 2
        o = [f'<rect x="{X(0)}" y="{Y(0)}" width="{L*s}" height="{L*s}" class="steel"/>',
             f'<rect x="{X(lx)}" y="{Y(lx)}" width="{d*s}" height="{d*s}" class="gate"/>']
        for (a, b, c, e) in [(0, 0, lx, lx), (L, 0, L - lx, lx), (0, L, lx, L - lx), (L, L, L - lx, L - lx)]:
            o.append(f'<line x1="{X(a)}" y1="{Y(b)}" x2="{X(c)}" y2="{Y(e)}" class="thin"/>')
        o.append(dim_h(X(0), X(L), Y(0) - 16, f'{br(L*1000,0)}'))
        o.append(f'<text x="{X(L/2)}" y="{Y(L)+40}" class="vt">Vista superior</text>')
        return ''.join(o)
    y0 = 40
    body = front(60, y0, 'Vista frontal') + front(60 + L * s + 110, y0, 'Vista lateral (porta de inspeção)', door=True) + topv(60 + 2 * (L * s + 110), y0)
    W = 60 + 2 * (L * s + 110) + L * s + 40
    return f'<svg viewBox="0 0 {W:.0f} {H:.0f}" class="dwg">{body}</svg>'

def dim_h(x1, x2, y, t):
    return (f'<line x1="{x1}" y1="{y}" x2="{x2}" y2="{y}" class="dim"/>'
            f'<line x1="{x1}" y1="{y-5}" x2="{x1}" y2="{y+5}" class="dim"/><line x1="{x2}" y1="{y-5}" x2="{x2}" y2="{y+5}" class="dim"/>'
            f'<text x="{(x1+x2)/2}" y="{y-4}" class="dt">{t}</text>')
def dim_v(x, y1, y2, t, left=False):
    tx = x - 6 if left else x + 6
    anchor = 'end' if left else 'start'
    return (f'<line x1="{x}" y1="{y1}" x2="{x}" y2="{y2}" class="dim"/>'
            f'<line x1="{x-5}" y1="{y1}" x2="{x+5}" y2="{y1}" class="dim"/><line x1="{x-5}" y1="{y2}" x2="{x+5}" y2="{y2}" class="dim"/>'
            f'<text x="{tx}" y="{(y1+y2)/2+4}" class="dt" text-anchor="{anchor}">{t}</text>')
