import asyncio, math, base64, json
from model import *
from draw import floor_plan, br, north, scalebar, section_mark, K
from draw2 import facade, section, WORDMARK, SYMBOL
from draw3 import implantacao, cobertura, setorizacao, fluxo_rebenef, fluxo_torra, corte_linha, FLOW
from hopper import hopper_svg
from calc import cap, RHO, ANG, FOLGA
import costs
from playwright.async_api import async_playwright

FF = '/home/claude/joao4503/ornatto/instagram/fonts/'
IMG = '/home/claude/sede/img/'
DATA = 'dez/2026'
PAGES = []
def page(title, body, prancha='', escala='', cls=''):
    PAGES.append(dict(title=title, body=body, prancha=prancha, escala=escala, cls=cls))

def img64(fn):
    return 'data:image/jpeg;base64,' + base64.b64encode(open(IMG + fn, 'rb').read()).decode()

def legend_items(pav, view, extra=None, cols=1):
    y0, y1, x0, x1 = view
    seen = {}
    for it in F:
        if it['pav'] != pav or not it['n']: continue
        cx, cy = (it['x0'] + it['x1']) / 2, (it['y0'] + it['y1']) / 2
        if x0 <= cx <= x1 and y0 <= cy <= y1: seen[it['n']] = it['nome']
    li = ''.join(f'<li><b>{n}</b>{t}</li>' for n, t in sorted(seen.items()))
    return f'<ul class="leg" style="column-count:{cols}">{li}</ul>'

def legend_line():
    nm = {v: next(e['nome'] for e in E if e['key'] == k) for k, v in NUM.items()}
    return '<ul class="leg">' + ''.join(f'<li><b>{n}</b>{nm[n]}</li>' for n in sorted(nm)) + '</ul>'

def rooms_list(pav, ids=None):
    rs = [r for r in R if r['pav'] == pav and (ids is None or r['id'] in ids)]
    return '<table class="tb sm"><tr><th>nº</th><th>Ambiente</th><th class="n">Área</th><th class="n">PD</th><th>Piso</th></tr>' + ''.join(
        f"<tr><td>{r['id']}</td><td>{r['nome']}</td><td class='n'>{br(r['area'])} m²</td><td class='n'>{br(r['h'])}</td><td>{r['piso']}</td></tr>" for r in rs) + '</table>'

q = quadro()
B = lambda k: next(b for b in BLOCOS if b['k'] == k)

# =========================================================================================== CAPA
cover = f'''<div class="cover">
<div class="cv-top"><img src="{WORDMARK}" class="cv-logo"/></div>
<div class="cv-mid"><div class="tag">Estudo preliminar de arquitetura e engenharia · Rev. 0</div>
<h1>Nova sede<br/><em>Ornatto Cafés Especiais</em></h1>
<p class="cv-sub">Rebeneficiamento · Torrefação · Envase · Administração · Sala de prova · Residência<br/>Bairro Belvedere, Capelinha – MG · Chapada de Minas</p></div>
<div class="cv-bot"><div class="cv-diag">{setorizacao(330).svg()}</div>
<div class="cv-meta"><div><b>Terreno</b>2 lotes fundo com fundo · 15 × 72 m · {br(q["terreno"],0)} m²</div><div><b>Área construída</b>{br(q["T"]+q["S"],0)} m² + terraço {br(q["terraco"],0)} m²</div>
<div><b>Data</b>{DATA}</div><div><b>Situação</b>estudo para decisão — não é projeto executivo</div></div></div></div>'''
page('', cover, cls='capa')

# =========================================================================================== SUMÁRIO E PREMISSAS
page('Sumário e premissas', f'''<div class="cols3">
<h2>O que este caderno contém</h2>
<ol class="toc">
<li>Conceito, setorização e quadro de áreas</li><li>Implantação dos dois lotes e logística (P01)</li><li>Planta baixa geral do térreo (P02)</li>
<li>Planta industrial — rebeneficiamento (P03)</li><li>Torra, envase e apoio (P04)</li><li>Recepção e sala de café (P05)</li><li>Escritório (P06)</li>
<li>Sala de prova e sala de amostras (P07)</li><li>2º pavimento — residência (P08)</li><li>Cobertura (P09)</li><li>Fachadas principal, posterior e laterais (P10–P11)</li>
<li>Cortes longitudinais e transversais (P12–P13)</li><li>Fluxogramas do rebeneficiamento e da torra/envase</li><li>Moegas, elevadores e transportadores</li>
<li>Torrefação: opções de dimensionamento · Envase: equipamentos</li><li>Estudos técnicos, instalações e segurança</li><li>Estimativa de investimento (3 padrões)</li>
<li>Perspectivas 3D externas e internas de todos os setores</li></ol>
<p>Todos os desenhos, cortes, fachadas e imagens 3D foram gerados <b>do mesmo modelo geométrico</b>: as perspectivas mostram exatamente as paredes, portas, janelas, máquinas e móveis das plantas, nas mesmas medidas. O arquivo DXF que acompanha este caderno traz as plantas em escala real (metros) para o escritório que fará o executivo.</p>
<h2>Confirmado pela Ornatto</h2>
<ul><li>Dois lotes de 15 × 36 m <b>fundo com fundo</b>: terreno de 15 × 72 m, com uma rua em cada extremidade.</li>
<li>Terreno plano ou quase plano.</li><li>Fachada principal e entrada de clientes na <b>rua mais movimentada</b> (aqui chamada Rua A); a outra é a Rua B (serviço).</li>
<li>Mesmas máquinas do galpão atual: catador de pedras, classificadora de peneiras e mesa densimétrica Pinhalense e selecionadora eletrônica Satake.</li></ul>
<h2>Premissas adotadas (confirmar antes do executivo)</h2>
<ul><li><b>Recuos:</b> 5,0 m na Rua A (estacionamento e praça) e pátio de 9,0 m na Rua B; laterais encostadas nas divisas, com empenas cegas. Confirmar na Lei de Uso e Ocupação de Capelinha.</li>
<li><b>Índices:</b> taxa de ocupação {br(q["TO"]*100,0)} % e coeficiente de aproveitamento {br(q["CA"],2)}. Área permeável em jardim {br(q["permeavel_jardim"],0)} m² + pisos drenantes; se a prefeitura exigir mais, o pátio da Rua B pode receber piso drenante.</li>
<li><b>Orientação solar</b> desconhecida: a passagem de serviço foi colocada a leste e o projeto pode ser espelhado sem perda.</li>
<li><b>Envelopes das máquinas</b> (comprimento, largura, altura, bocas de entrada/saída) são os mesmos da Etapa 2 e são <b>premissas</b>: substituir pelos dados de plaqueta/catálogo antes de fixar plataformas e moegas.</li>
<li><b>Capacidades nominais</b> informadas: catador 30–120 sc/h, classificadora 30–130 sc/h, densimétrica 30–130 sc/h, Satake 30 sc/h. Saca de 60 kg; densidade aparente adotada {br(RHO,0)} kg/m³.</li>
<li><b>Torrador:</b> capacidade não definida (o caderno apresenta opções). A sala comporta até um torrador de 60 kg/batelada com posição reservada para um segundo.</li>
<li><b>Ruas:</b> nomes e larguras genéricos; norte indicativo.</li></ul>
<div class="warn">Estudo preliminar. Fundações, estruturas, instalações, gás, prevenção de incêndio e classificação de áreas com poeira combustível exigem projeto executivo assinado por profissionais habilitados (ART/RRT) e aprovação na Prefeitura e no Corpo de Bombeiros de MG.</div>
</div>''')

# =========================================================================================== CONCEITO
setor_rows = ''.join(f"<tr><td><span class='sw' style='background:{SETOR[k]['c']}'></span>{SETOR[k]['nome']}</td><td class='n'>{br(v)} m²</td></tr>" for k, v in q['por_setor'].items())
page('Conceito e setorização', f'''<div class="grid2"><div>
<h2>Uma empresa, três ruas internas</h2>
<p>O terreno é longo e estreito (15 × 72 m) com uma rua em cada ponta. Em vez de um galpão único, a sede foi organizada como uma <b>sequência de volumes</b> que vai do mais público ao mais industrial:</p>
<ol><li><b>Rua A — face pública.</b> Estacionamento de visitantes, praça de acesso e o <b>bloco social</b>: recepção com a sala de café Ornatto, escritório, sala de prova e amostras. A residência fica no 2º pavimento, com escada privativa e porta própria na fachada.</li>
<li><b>Pátio-jardim (3 m).</b> Separa fisicamente o social da produção, dá luz natural difusa à sala de prova e cria a passarela de vidro de acesso controlado.</li>
<li><b>Bloco de torra e envase.</b> Torra num canto próprio, envase em sala controlada, corredor técnico limpo no meio e, encostada ao galpão, a faixa de apoio (vestiários, sala técnica e antecâmara de transferência do café verde).</li>
<li><b>Galpão de rebeneficiamento.</b> Pé-direito livre de {br(GALPAO_LIVRE)} m, linha completa ao longo da divisa oeste, corredor de empilhadeira e estoques em paletes.</li>
<li><b>Rua B — face de serviço.</b> Pátio de carga e descarga sob marquise atirantada, filtro de mangas, central de GLP e vagas de funcionários.</li></ol>
<p>O resultado é que <b>visitante nenhum cruza a operação</b>, o café bruto entra e o rebeneficiado sai pela Rua B, e o produto acabado Ornatto sai pela Rua A, onde está o cliente.</p>
<h3>Distâncias que protegem o social</h3>
<p>Da sala de prova até a parede do galpão há 22 m, com o pátio-jardim, o bloco de torra e a faixa de apoio no meio. A poeira do rebeneficiamento não tem caminho direto: entre o galpão e qualquer sala limpa existem <b>duas portas</b> (antecâmara ou transferência com portas rápidas).</p>
</div><div>
<div class="fig">{setorizacao(210).svg()}</div>
<h3>Quadro de áreas</h3>
<table class="tb"><tr><th>Setor</th><th class="n">Área útil</th></tr>{setor_rows}
<tr class="tot"><td>Térreo (ambientes)</td><td class="n">{br(q["T"])} m²</td></tr><tr class="tot"><td>2º pavimento (residência)</td><td class="n">{br(q["S"])} m²</td></tr>
<tr><td>Terraço coberto da residência</td><td class="n">{br(q["terraco"])} m²</td></tr><tr><td>Marquise do pátio de carga</td><td class="n">{br(q["marquise"])} m²</td></tr>
<tr class="tot"><td>Terreno</td><td class="n">{br(q["terreno"])} m²</td></tr><tr><td>Taxa de ocupação · coeficiente de aproveitamento</td><td class="n">{br(q["TO"]*100,0)} % · {br(q["CA"],2)}</td></tr></table>
<p class="sm">Áreas medidas pelos eixos das paredes no modelo. Valores para o estudo; o executivo recalcula pelas faces internas.</p>
</div></div>''')

# =========================================================================================== P01 IMPLANTAÇÃO
leg_flow = ''.join(f"<li><span class='ln' style='background:{c}'></span>{t}</li>" for k, (c, t) in FLOW.items())
page('Implantação geral dos dois lotes', f'''<div class="fig">{implantacao(250).svg()}</div>
<div class="grid3 small"><div><h3>Fluxos</h3><ul class="flows">{leg_flow}</ul></div>
<div><h3>Acessos</h3><p><b>Rua A:</b> clientes e compradores (praça e porta pivotante de vidro), residência (porta própria na torre da escada), portão de serviço de 2,2 m para a passagem lateral (produto acabado e funcionários da torra/envase), 2 vagas (1 PNE) e vaga de carga leve.</p>
<p><b>Rua B:</b> portão de correr de 10 m para caminhões, portão de pedestres de funcionários, pátio de 9 m com marquise de 6 m em balanço, 2 vagas de funcionários.</p></div>
<div><h3>Separação dos fluxos de café</h3><p><b>Bruto</b> entra pela Rua B direto na Moega 1. <b>Rebeneficiado</b> volta pelo corredor de empilhadeira e sai pelo mesmo portão, sem passar pelo bruto em estoque (lados opostos do corredor). <b>Verde para torra</b> atravessa a antecâmara de transferência. <b>Acabado</b> sai do envase pela passagem leste até a Rua A. Nenhum desses fluxos cruza o de visitantes.</p></div></div>''',
     'P01', '1:250')

# =========================================================================================== LOGÍSTICA (texto)
page('Logística e circulação', f'''<div class="cols3">
<h2>Por que a Rua B é a rua do caminhão</h2>
<p>O galpão precisa de portão alto e pátio de manobra; o cliente precisa de vitrine e estacionamento. Com a fachada social voltada para a rua movimentada, a Rua B fica livre para a operação. O caminhão entra de ré no pátio (9 m de profundidade + marquise de 6 m em balanço, sem pilares no caminho) e encosta no portão de 5,0 × 5,0 m. A descarga acontece coberta, sobre a área livre de descarga junto à Moega 1. Um caminhão-toco pode entrar parcialmente no galpão em dia de chuva.</p>
<h3>Recebimento → expedição</h3>
<ul><li>Big bag pelo pórtico sobre a grade da Moega 1 (+1,00 m); sacaria despejada na mesma grade, na altura de trabalho.</li>
<li>Café bruto que aguarda vez: estoque de {CAP_ZONA["bruto"]} posições de palete (≈ {CAP_ZONA["bruto"]*SACAS_PALETE} sc) logo atrás do portão.</li>
<li>Frações em espera: {CAP_ZONA["fracoes"]} posições (≈ {CAP_ZONA["fracoes"]*SACAS_PALETE} sc). Café aprovado: {CAP_ZONA["aprovado"]} posições (≈ {CAP_ZONA["aprovado"]*SACAS_PALETE} sc) junto à saída da Satake e à transferência para a torra.</li>
<li>Expedição do rebeneficiado pelo corredor de 3,00 m, de volta ao portão.</li></ul>
<h2>Funcionários</h2>
<p>A equipe do galpão entra pela Rua B (portão de pedestres) e usa a porta de pessoal do galpão. Para chegar aos vestiários e ao refeitório, passa pela antecâmara (duas portas) e entra no corredor técnico limpo. A equipe de torra e envase entra pela Rua A, pelo portão de serviço e pela passagem leste, e acessa o corredor pela porta lateral da passarela. Os vestiários funcionam como <b>barreira</b>: entra-se com a roupa de rua e sai-se uniformizado.</p>
<h2>Visitantes e compradores</h2>
<p>Praça → hall com o painel da marca → sala de café (balcão voltado para o hall) → sala de prova pela porta de vidro. Para mostrar a produção sem expor o visitante a poeira, existe uma <b>rota de visitação</b> controlada: passarela de vidro → corredor técnico, com visores para a torra e para o envase. Com touca e jaleco, um comprador vê a torra e a embalagem sem entrar nelas.</p>
<h2>Moradores</h2>
<p>Porta própria na fachada, dentro da torre verde com o símbolo Ornatto, escada em U até o 2º pavimento. Não há ligação com a operação; uma porta de serviço interna pode ser prevista, trancada, se os moradores forem da família.</p>
<h2>Produto acabado</h2>
<p>Envase → estoque de produto acabado → porta de correr para a passagem de serviço → portão da Rua A, onde param a van, os Correios ou o cliente que retira. Pequeno volume, alta frequência: faz sentido sair pela rua onde está o cliente, sem cruzar o café bruto.</p>
<h3>Melhorias avaliadas e descartadas</h3>
<ul><li><b>Faixa de rolamento de rua a rua:</b> exigiria 4 m de largura em 72 m de comprimento (≈ 290 m²), tirando largura do galpão. A separação foi obtida com os dois acessos, sem a faixa.</li>
<li><b>Docas elevadas:</b> o volume não justifica; empilhadeira ou paleteira no nível do piso é mais flexível para big bag e sacaria.</li></ul>
</div>''')

# =========================================================================================== P02 TÉRREO GERAL
s = floor_plan('T', (0, 72, 0, 15), 200, numbers=False, ids_only=True)
section_mark(s, 'A', 7.5, -1.2, 7.5, 73.0, noline=True)
for nm, yy in (('B', 46.2), ('C', 17.0), ('D', 30.0)):
    section_mark(s, nm, -0.9, yy, 15.9, yy)
page('Planta baixa geral do térreo', f'''<div class="fig">{s.svg()}</div>
<div class="grid2 small"><div>{rooms_list('T', [r['id'] for r in R if r['pav']=='T'][:13])}</div><div>{rooms_list('T', [r['id'] for r in R if r['pav']=='T'][13:])}</div></div>''', 'P02', '1:200')

# =========================================================================================== P03 INDUSTRIAL
v = (41.5, 72.0, 0, 15)
s = floor_plan('T', v, 100, label_size=2.4)
section_mark(s, 'B', 15.9, 46.2, -0.9, 46.2)
section_mark(s, 'E', 3.3, 41.2, 3.3, 63.8, noline=True)
page('Planta industrial — rebeneficiamento', f'''<div class="grid-plan"><div class="fig">{s.svg()}</div><div class="side">
<h3>Linha (numeração)</h3>{legend_line()}
<h3>Leitura</h3><p>Linha ao longo da divisa oeste, fluxo dos fundos (Rua B) para a frente. A Satake fica junto à transferência para a torra; o café aprovado sai dela direto para o estoque de paletes ao lado da porta de transferência.</p>
<p>Corredor de empilhadeira de 3,00 m. Área livre de descarga de 5 × 2 m no portão. Plataformas: catador a +2,00 m e Satake a +2,40 m, com escadas e guarda-corpos de 1,10 m.</p>
<p>Poços: E1 {br(Z["pit_E1"])} m, E3 {br(Z["pit_E3"])} m, Moega 1 e Moega 3 rebaixadas. Filtro de mangas no pátio externo.</p></div></div>''', 'P03', '1:100')

# =========================================================================================== P04 TORRA/ENVASE
v = (22.5, 42.5, 0, 15)
s = floor_plan('T', v, 75, label_size=2.4, pad=(2.2, 1.8, 0.8, 1.6))
section_mark(s, 'D', -0.6, 30.0, 15.6, 30.0)
page('Torra, envase e apoio', f'''<div class="grid-plan"><div class="fig">{s.svg()}</div><div class="side">
<h3>Equipamentos e mobiliário</h3>{legend_items('T', v)}
<p class="sm">Envelope do torrador = espaço reservado para uma máquina de até 60 kg/batelada com resfriador (confirmar com o fabricante escolhido). Posição 27 fica livre para o segundo torrador.</p></div></div>''', 'P04', '1:75')

# =========================================================================================== P05 RECEPÇÃO
v = (4.6, 15.8, 2.3, 13.2)
s = floor_plan('T', v, 60, label_size=2.4, pad=(2.2, 1.8, 0.8, 1.6), line=False)
page('Recepção, hall e sala de café Ornatto', f'''<div class="grid-plan"><div class="fig">{s.svg()}</div><div class="side">
<h3>Mobiliário e equipamentos</h3>{legend_items('T', (4.6, 15.8, 2.3, 13.2))}
<h3>Diretrizes</h3><ul><li>Porta pivotante de vidro de 1,80 m e vidro piso-teto: o hall é vitrine para a rua.</li>
<li>Painel de marca em madeira com letras em bronze retroiluminadas na parede da escada, visível de quem entra.</li>
<li>Sala de café com balcão de 2,40 m voltado ao hall (banquetas do lado do visitante) e bancada de trabalho com espresso, moedores, pia e filtro.</li>
<li>Copa de apoio atrás do café (lava-louças, estoque de café e insumos) e porta de serviço para a passagem (lixo e reposição sem passar pelo hall).</li>
<li>Iluminação: trilho com spots dirigidos ao painel e ao balcão, pendentes sobre o balcão, luz geral indireta no forro.</li></ul></div></div>''', 'P05', '1:60')

# =========================================================================================== P06 ESCRITÓRIO
v = (4.6, 11.0, 7.8, 13.2)
s = floor_plan('T', v, 50, label_size=2.4, pad=(2.0, 1.8, 0.8, 1.6), line=False)
page('Escritório administrativo', f'''<div class="grid-plan"><div class="fig">{s.svg()}</div><div class="side">
<h3>Mobiliário</h3>{legend_items('T', v)}
<h3>Diretrizes</h3><ul><li>Canto mais protegido do ruído: frente do lote, a mais de 30 m do galpão.</li>
<li>Duas faces de janela (frente e leste) para luz natural cruzada; brise ou película na face mais exposta ao sol.</li>
<li>Porta de vidro para o hall: recebe cliente comercial sem atravessar a empresa.</li>
<li>Mesa de reunião para 6 pessoas junto à janela, mesa principal, armários e arquivos na parede do hall.</li>
<li>Isolamento acústico: drywall duplo com lã mineral na divisa com o hall, forro acústico e porta com vedação.</li>
<li>Climatização por split inverter com renovação de ar filtrado.</li></ul></div></div>''', 'P06', '1:50')

# =========================================================================================== P07 PROVA + AMOSTRAS
v = (13.2, 20.4, -0.4, 7.2)
s = floor_plan('T', v, 50, label_size=2.4, pad=(1.8, 1.6, 0.6, 1.6), line=False)
va = (13.3, 17.0, -0.3, 2.9)
sa = floor_plan('T', va, 40, label_size=2.6, pad=(1.6, 1.4, 0.4, 1.4), line=False)
page('Sala de prova e sala de amostras', f'''<div class="grid-prova"><div class="fig">{s.svg()}<div class="cap">Sala de prova — 1:50</div></div>
<div class="fig">{sa.svg()}<div class="cap">Sala de amostras — 1:40</div></div><div class="side">
<h3>Itens</h3>{legend_items('T', v)}
<h3>Sala de prova (≈ {br(RM["04"]["area"],0)} m²)</h3><ul><li>Mesa de prova de 3,0 × 1,2 m para 6 a 8 provadores, com circulação de 0,9 a 1,4 m em volta.</li>
<li>Bancada com moedores, balança e chaleiras; pia com água filtrada por osmose; armários de xícaras.</li>
<li>Luz natural difusa pelo pátio-jardim + iluminação uniforme (luminárias lineares, ≈ 5.000 K, alto IRC) para avaliar o café seco.</li>
<li>Paredes e bancadas neutras, sem cheiro: sem tinta à base de solvente na entrega, sem aromatizador; renovação de ar filtrado e exaustão própria.</li>
<li>Silêncio: forro acústico, portas com vedação, nenhuma máquina na parede.</li></ul>
<h3>Sala de amostras</h3><ul><li>Sem janela (sem sol direto), ar-condicionado e desumidificador (meta: 20–22 °C, UR 50–60 %), termo-higrômetro.</li>
<li>Prateleiras separadas para amostras verdes e torradas; etiquetas por produtor, variedade, safra, processo e pontuação (QR na etiqueta ligado à planilha de lotes).</li>
<li>Porta direta para a sala de prova.</li></ul></div></div>''', 'P07', '1:50 · 1:40')

# =========================================================================================== P08 2º PAVIMENTO
v = (4.5, 24.0, 0, 15)
s = floor_plan('S', v, 75, label_size=2.4, pad=(2.2, 1.8, 0.8, 1.6))
section_mark(s, 'C', -0.6, 17.0, 13.6, 17.0)
page('2º pavimento — residência', f'''<div class="grid-plan"><div class="fig">{s.svg()}</div><div class="side">
{rooms_list('S')}
<h3>Diretrizes</h3><ul><li>Fica toda sobre o bloco social: nada sobre o galpão, a torra ou as moegas — o pé-direito industrial não é afetado.</li>
<li>Duas suítes com banheiro próprio, estar com copa, lavanderia e terraço coberto com pergolado voltado para o pátio-jardim.</li>
<li>Acesso só pela escada privativa da fachada.</li>
<li>Conforto: laje de cobertura com isolamento térmico, esquadrias com vidro laminado acústico, brises de madeira na fachada; a sala de torra fica a 7 m, do outro lado do pátio-jardim, e a chaminé (a 12 m) sai acima da cobertura mais alta.</li></ul></div></div>''', 'P08', '1:75')

# =========================================================================================== P09 COBERTURA
page('Planta de cobertura', f'''<div class="fig">{cobertura(200).svg()}</div>
<div class="grid3 small"><div><h3>Galpão</h3><p>Telha termoacústica (aço + núcleo PIR/EPS 30–50 mm) em duas águas com 5 %, sobre tesouras metálicas. Calhas internas às platibandas, junto às divisas, com condutores embutidos e caixas de areia. Faixas de policarbonato para luz natural; exaustores eólicos na cumeeira. Área opcional para fotovoltaico na água leste.</p></div>
<div><h3>Torra e envase</h3><p>Telha termoacústica em água única para leste. Chaminé do torrador em aço inox, saindo acima da cobertura mais alta do entorno imediato; exaustores mecânicos sobre a torra e a área de descanso.</p></div>
<div><h3>Bloco social</h3><p>Laje impermeabilizada (manta + proteção mecânica + isolamento térmico) com 1 %; condensadoras do ar-condicionado sobre a laje; caixa d’água no topo da torre da escada (+8,60); pergolado de madeira sobre o terraço.</p></div></div>''', 'P09', '1:200')

# =========================================================================================== FACHADAS
fa, ta = facade('A', 100); fb, tb_ = facade('B', 100)
fa.pl = fb.pl = 1.2; fa.pr = fb.pr = 1.8
page('Fachadas principal e posterior', f'''<div class="grid2"><div class="fig">{fa.svg()}<div class="cap">{ta}</div></div><div class="fig">{fb.svg()}<div class="cap">{tb_}</div></div></div>
<div class="grid3 small"><div><h3>Materiais</h3><p>Térreo social em concreto aparente claro e vidro; volume superior revestido em painéis verde-escuro (verde Ornatto) com brises de madeira; torre da escada em verde com o símbolo da marca em bronze; marquise de entrada em madeira.</p></div>
<div><h3>Marca</h3><p>Logotipo oficial (assets da marca) aplicado em letras-caixa, retroiluminadas, na fachada principal e no galpão. Na Rua B, o logotipo fica acima do portão, visível de quem chega com café.</p></div>
<div><h3>Galpão</h3><p>Base de 3 m em bloco de concreto (resistente a impacto de empilhadeira) e fechamento em telha metálica verde com frisos horizontais — o volume industrial com a mesma cor da marca, sem aparência de barracão agrícola.</p></div></div>''', 'P10', '1:100')
fl, tl = facade('L', 200); fo, to_ = facade('O', 200)
page('Fachadas laterais', f'''<div class="fig">{fl.svg()}<div class="cap">{tl}</div></div><div class="fig">{fo.svg()}<div class="cap">{to_}</div></div>
<p class="small">As laterais encostam nas divisas e por isso não têm aberturas (exigência do Código Civil para paredes a menos de 1,50 m da divisa). A luz e a ventilação do galpão vêm das fachadas de frente e fundos (faixas de janela altas) e da cobertura; as do bloco social, da frente, da passagem leste e do pátio-jardim.</p>''', 'P11', '1:200')

# =========================================================================================== CORTES
sa_ = section('AA', 200); sb = section('BB', 125); sc = section('CC', 125)
page('Cortes', f'''<div class="fig">{sa_.svg()}<div class="cap">Corte A-A — longitudinal pelo eixo da passarela e do corredor técnico (x = 7,50 m), olhando para oeste</div></div>
<div class="grid2"><div class="fig">{sb.svg()}<div class="cap">Corte B-B — transversal no galpão (y = 46,2 m), olhando para a Rua B</div></div>
<div class="fig">{sc.svg()}<div class="cap">Corte C-C — transversal no bloco social (y = 17,0 m): sala de prova e suíte 2</div></div></div>''', 'P12', '1:200 · 1:125')
sd = section('DD', 100)
page('Corte da torra e do envase', f'''<div class="grid-plan"><div class="fig">{sd.svg()}<div class="cap">Corte D-D — transversal no bloco de torra (y = 30,0 m), olhando para a Rua B</div></div><div class="side">
<h3>Alturas</h3><ul><li>Sala de torrefação sem forro, pé-direito de 6,00 m sob as vigas: espaço para carregador a vácuo, ciclone e passagem da chaminé.</li>
<li>Envase, descanso e produto acabado com forro a 3,20 m (lavável, liso), formando um ambiente fechado sobre o qual correm os dutos.</li>
<li>Corredor técnico com forro a 3,00 m; a tubulação de transporte a vácuo cruza acima dele, entre a torra e os silos de descanso.</li>
<li>Cobertura do bloco a +6,40 com platibanda a +7,00; o galpão (+10,50) fica atrás.</li></ul>
<h3>Isolamentos</h3><ul><li>Paredes da torra em bloco de concreto, resistentes ao fogo, com porta corta-fogo para o corredor.</li>
<li>Envase com pressão positiva (insuflamento filtrado) para que o ar sempre saia da sala, nunca entre.</li></ul></div></div>''', 'P13', '1:100')

# =========================================================================================== FLUXOGRAMAS
page('Fluxograma do rebeneficiamento', f'''<div class="fig flow">{fluxo_rebenef()}</div>
<div class="grid3 small"><div><h3>Gargalo e controle de vazão</h3><p>A Satake ({br(cap["Q_sat"],0)} sc/h nominal; ≈ {br(cap["Q_sat_op"],0)} sc/h com 80 % de eficiência) dita o ritmo. Tudo a montante trabalha folgado e em batelada, e a Moega 3 (25 sc) funciona como pulmão: o E3 é comandado pelo sensor de nível da Moega 4, então a eletrônica nunca fica sem café nem afogada.</p></div>
<div><h3>Melhorias em relação ao fluxo de referência</h3><ul><li>A "Moega 3 (repasse da densimétrica)" e a "Moega 4 (entrada da Satake)" ficaram com papéis claros: M3 é o pulmão no piso; M4 é só a carga sobre a máquina.</li>
<li>A Moega 5 foi dividida em <b>5A (aceito)</b> e <b>5B (rejeito)</b>, com ensaque separado.</li><li>Ímã na saída da M1 e pontos de amostragem fixos.</li></ul></div>
<div><h3>Por que as frações saem antes da densimétrica</h3><p>A classificadora separa por peneira. Só a fração escolhida para o lote segue para a M2; as demais são ensacadas e voltam depois, em campanha. Isso evita misturar peneiras na mesa e mantém a densimétrica regulada para um tamanho de grão por vez.</p></div></div>''')
page('Fluxograma da torra e do envase', f'''<div class="fig flow">{fluxo_torra()}</div>
<p class="small">O fluxo é contínuo e em uma direção: verde (fundos do bloco) → torra → descanso → envase → produto acabado (frente do bloco) → Rua A. Torra e envase nunca dividem sala com o rebeneficiamento; o café verde chega pela antecâmara de transferência com duas portas rápidas.</p>''')

# =========================================================================================== MOEGAS
def aco(m):
    L, d, Hc, Hp = m['L'], m['d'], m['Hc'], m['Hp']
    slant = math.hypot(Hc, (L - d) / 2)
    A = 4 * L * (Hp + 0.1) + 4 * (L + d) / 2 * slant + L * L + 4 * d * 0.15
    return A, A * 0.003 * 7850
rows = ''
for k, m in MO.items():
    e = next(x for x in E if x['key'] == k)
    aut = f"{br(m['aut'],0)} min" if m['aut'] < 120 else f"≈ {br(m['aut']/60,1)} h"
    rows += (f"<tr><td><b>{k}</b> {m['nome'].split('—')[1].strip()}</td><td class='n'>{m['sacas']}</td><td class='n'>{br(m['L'],2)} × {br(m['L'],2)}</td><td class='n'>{br(m['H'],2)}</td>"
             f"<td class='n'>{br(m['v_geom'],2)}</td><td class='n'>{br(m['vale'],1)}°</td><td class='n'>{aut}</td><td class='n'>{br(e['tip']-NECK,2)} / {br(e['z1'],2)}</td><td class='n'>{br(aco(m)[1],0)}</td></tr>")
page('Dimensionamento preliminar das moegas', f'''<table class="tb"><tr><th>Moega</th><th class="n">Sacas</th><th class="n">Boca (m)</th><th class="n">Altura do corpo (m)</th><th class="n">Volume (m³)</th><th class="n">Ângulo do vale</th><th class="n">Autonomia</th><th class="n">Cotas base/topo (m)</th><th class="n">Aço (kg) ≈</th></tr>{rows}</table>
<p class="sm">Corpo prismático + tronco de pirâmide até a boca de 250 × 250 mm; paredes a {br(ANG,0)}° (vale a ≈ {br(MO["M1"]["vale"],1)}°, acima do ângulo de escoamento do café verde); densidade {br(RHO,0)} kg/m³; 10 % de folga de borda. Aço estimado em chapa de 3 mm, sem perfis de apoio. Autonomia = sacas ÷ vazão da máquina que a moega alimenta.</p>
<div class="grid2"><div class="card"><h3>{MO["M1"]["nome"]}</h3>{hopper_svg(MO["M1"])}<p class="sm">{MO["M1"]["func"]} Mais larga e mais rasa que na Etapa 2 (2,00 m de boca) para reduzir a profundidade do poço do E1.</p></div>
<div class="card"><h3>{MO["M3"]["nome"]}</h3>{hopper_svg(MO["M3"])}<p class="sm">{MO["M3"]["func"]} Saída excêntrica voltada para o pé do E3.</p></div></div>
<div class="grid3 small"><div><h3>Estrutura e descarga</h3><p>Chapa de aço carbono 3 mm com pintura epóxi de grau alimentício (ou inox 304 na 5A, que recebe o café pronto), cantoneiras de reforço e pernas em perfil apoiadas no piso ou na plataforma. Registro de gaveta (guilhotina) na boca e válvula de vazão regulável.</p></div>
<div><h3>Controle de vazão</h3><p>Sensores de nível (mín./máx.) na M3 e na M4; a M4 comanda o E3. Sensor de nível máximo na M1 para o operador do pórtico. Na M2, registro manual com graduação para regular a alimentação da mesa.</p></div>
<div><h3>Limpeza e manutenção</h3><p>Porta de inspeção em cada moega, cantos internos arredondados, boca de limpeza no fundo, escada fixa para as moegas elevadas, acesso pela plataforma à M4 e grade removível com ímã na M1. Esvaziamento total entre lotes (rastreabilidade).</p></div></div>''')

# =========================================================================================== ELEVADORES
el_rows = ''
caps = {'E1': cap['elev_rec'], 'E2': cap['elev_rec'], 'E3': cap['elev_sat']}
funcs = {'E1': 'M1 → catador de pedras', 'E2': 'classificadora → Moega 2', 'E3': 'Moega 3 → Moega 4 (Satake)'}
for k in ('E1', 'E2', 'E3'):
    e = next(x for x in E if x['key'] == k)
    el_rows += f"<tr><td><b>{k}</b></td><td>{funcs[k]}</td><td class='n'>{br(e['z0'],2)}</td><td class='n'>{br(e['z1'],2)}</td><td class='n'>{br(e['z1']-e['z0'],2)}</td><td class='n'>≥ {br(caps[k],1)} t/h</td></tr>"
bi_rows = ''.join(f"<tr><td>{b['nome']}</td><td class='n'>{br(b['dz'],2)}</td><td class='n'>{br(b['h'],2)}</td><td class='n'>{br(b['ang'],0)}°</td></tr>" for b in bica_info())
page('Posicionamento dos elevadores e transportadores', f'''<div class="grid-plan"><div class="fig">{corte_linha(100).svg()}</div><div class="small"><h3>Elevadores de canecas</h3><table class="tb sm"><tr><th></th><th>Função</th><th class="n">Pé (m)</th><th class="n">Cabeça (m)</th><th class="n">Altura (m)</th><th class="n">Capacidade de projeto</th></tr>{el_rows}</table>
<p class="sm">Capacidade = vazão de projeto do trecho × 1,25 (canecas nunca trabalham cheias). Canecas de plástico ou aço com velocidade baixa (≈ 1,0–1,2 m/s) para não quebrar o grão; padronizar E1 e E2 no mesmo modelo simplifica peças de reposição. Poços de concreto armado impermeabilizados, com dreno e tampa; cabeça com plataforma de manutenção e ponto de ancoragem (NR-35).</p>
<h3>Bicas (transporte por gravidade)</h3><table class="tb sm"><tr><th>Trecho</th><th class="n">Queda (m)</th><th class="n">Horizontal (m)</th><th class="n">Inclinação</th></tr>{bi_rows}</table>
<p class="sm">Todas com inclinação ≥ 45° (critério adotado para café verde), por isso as cotas da linha foram fixadas a partir das bicas: catador a +2,00, Satake a +2,40 e cabeça do E3 a +{br(Z["E3_top"])} m, com {br(GALPAO_LIVRE-Z["E3_top"])} m de folga sob as tesouras. Bicas em tubo de aço Ø 150–200 mm com visores e curvas de raio longo; nenhum transportador horizontal é necessário.</p></div></div>''', 'P14', '1:100')

# =========================================================================================== TORRA – OPÇÕES
opts = [15, 30, 60, 120]
orows = ''
for b in opts:
    verde_h = b * 4; torr_h = verde_h * 0.83
    orows += (f"<tr><td><b>{b} kg</b></td><td class='n'>{verde_h:.0f}</td><td class='n'>{br(torr_h,0)}</td><td class='n'>{br(verde_h*8/60,0)}</td><td class='n'>{br(torr_h*8,0)}</td>"
              f"<td class='n'>{br(torr_h*8*22/1000,1)}</td><td class='n'>{br(torr_h*8*22*4,0)}</td><td>{dict([(15,'cabe com folga; sala comporta 2 unidades'),(30,'cabe com folga + 2º torrador'),(60,'cabe; reserva para 2º de até 30 kg'),(120,'cabe sozinho, sem reserva')])[b]}</td></tr>")
ref = ''.join(f"<li>{a}: <b>{costs.brl(v)}</b> — {c}</li>" for a, v, c in costs.TORRA_REF)
page('Torrefação — opções de dimensionamento', f'''<table class="tb"><tr><th>Batelada (café verde)</th><th class="n">Verde kg/h</th><th class="n">Torrado kg/h</th><th class="n">Sacas verdes por turno de 8 h</th><th class="n">Torrado kg por turno</th><th class="n">Torrado t/mês (22 dias, 1 turno)</th><th class="n">Pacotes de 250 g/mês</th><th>Na sala projetada</th></tr>{orows}</table>
<p class="sm">Cálculo: 4 bateladas por hora (ciclo de ≈ 15 min, valor típico a confirmar com o fabricante) e quebra de peso de 17 % na torra. São ordens de grandeza para comparar opções, não especificação de máquina.</p>
<div class="grid3 small"><div><h3>Dados necessários para escolher o torrador</h3><ol><li>Volume torrado hoje e meta para 3 e 5 anos (kg/mês), separando grão e moído.</li><li>Tamanho dos lotes: em cafés especiais, bateladas menores dão flexibilidade (microlotes, perfis diferentes).</li>
<li>Turnos previstos e dias de torra por semana.</li><li>Fonte de energia: GLP (central na Rua B) ou elétrico (exige maior potência elétrica — ver instalações).</li>
<li>Exigência de controle de fumaça e odor (vizinhança residencial no Belvedere): pós-combustor ou filtro.</li><li>Software de perfil e registro de curvas; assistência técnica e peças na região.</li><li>Orçamento e prazo de entrega.</li></ol></div>
<div><h3>Regra de escolha sugerida</h3><p>Escolher a menor batelada que atenda à meta de 5 anos <b>em um turno, com até 70 % de ocupação</b>. A sala (6,8 × 10 m, PD 6 m) foi dimensionada para crescer sem obra: recebe um torrador de até 60 kg/batelada e mantém a posição 27 livre para um segundo torrador.</p>
<h3>Espaço que cada opção exige</h3><p>Além da máquina: carregador de verde, circulação de 1,0 m em volta, área de carregamento com paletes, ciclone/chaminé e bancada de CQ. A planta reserva 3,6 × 2,2 m para o conjunto torrador + resfriador e mais 4 × 3 m de manobra.</p></div>
<div><h3>Referências de preço encontradas</h3><ul>{ref}</ul><p class="sm">Anúncios públicos usados só como ordem de grandeza; cotação formal com 3 fabricantes. Instalação, chaminé, gás e exaustão estão na estimativa da área de torra.</p>
<h3>Itens da área de torra</h3><p>Recebimento do verde (porta rápida da transferência), estoque de verde (≈ 6 paletes), carregador a vácuo, torrador, resfriador, ciclone de película com coleta, chaminé, exaustão e reposição de ar, silos de descanso, moedores, bancada de CQ, extintores e porta corta-fogo.</p></div></div>''')

# =========================================================================================== ENVASE
page('Envase e embalagem Ornatto', f'''<div class="cols3">
<h2>Linha em U</h2><p>Descanso → dosadora/pesadora → seladora com codificação de lote e validade → balança de conferência → rotulagem e encaixotamento → estoque de produto acabado. A mesma linha atende 250 g, 500 g e 1 kg trocando o ajuste da dosadora e a largura da seladora. Kits e embalagens especiais (latas, caixas presente) ficam na mesa central e na seladora a vácuo.</p>
<h3>Equipamentos (padrão intermediário)</h3><ul><li><b>Dosadora/pesadora semiautomática</b>: rosca sem-fim para moído e dosador volumétrico ou balança para grãos.</li><li><b>Seladora contínua</b> com <b>codificador</b> (hot stamp ou jato de tinta) para lote e validade.</li>
<li><b>Válvula desgaseificadora</b>: o caminho mais simples é comprar a embalagem com a válvula já aplicada pelo fornecedor; aplicador próprio só se for usar bobina.</li><li><b>Balança de conferência</b> (checkweigher) com rejeição — exigência de controle metrológico do conteúdo nominal.</li>
<li><b>Rotuladora semiautomática</b> e mesa de encaixotamento.</li><li><b>Seladora a vácuo</b> para embalagens especiais.</li></ul>
<h3>Capacidade necessária (exemplo)</h3><p>Com torrador de 30 kg em um turno (≈ 17 t/mês), todo em pacotes de 250 g, seriam ≈ 70 mil pacotes/mês, ≈ 3.200 por dia, ≈ 400 por hora. Uma linha semiautomática atende o começo; a partir desse volume vale migrar para uma envasadora automática (vertical ou de pouch pré-formado). A sala tem 6,8 × 5,2 m e comporta essa troca sem reforma.</p>
<h2>Ambiente controlado</h2><ul><li>Piso epóxi, paredes laváveis claras, forro liso a 3,20 m, cantos arredondados.</li><li>Pressão positiva com ar filtrado e controle de umidade (o café torrado absorve umidade e odores).</li>
<li>Lavatório e troca de jaleco/touca na entrada pelo corredor; visor de vidro para a rota de visitação.</li><li>Identidade Ornatto: parede de fundo com o símbolo da marca e os nomes dos cafés (Mel do Engenho, Flor de Laranjeira, Reserva do Alambique, Tropical da Chapada, Café Gourmet, Cana Caiana).</li></ul>
<h2>Estoque e expedição</h2><p>Estantes de produto acabado por café e tamanho, mesa de conferência e montagem de pedidos, insumos de embalagem (bags, rótulos, caixas) junto à porta. Saída pela passagem de serviço para a Rua A.</p>
<h3>Rotulagem obrigatória</h3><p>O rótulo segue os requisitos já levantados para as embalagens Ornatto (Portaria SDA 570/2022, RDC 727/2022 e Portaria Inmetro 249/2021): denominação de venda, peso líquido, lote, validade, identificação do fabricante, e o código de barras GTIN para o varejo e o Mercado Livre.</p>
</div>''')

# =========================================================================================== ESTUDOS TÉCNICOS
page('Estudos técnicos preliminares', f'''<div class="cols3">
<h2>Fundação</h2><p>Depende de <b>sondagem SPT</b> (mínimo 3 furos ao longo do terreno), obrigatória antes do executivo. Hipótese de trabalho para solo comum da Chapada: blocos sobre estacas escavadas nos pilares do galpão e do bloco social; vigas baldrame sob as alvenarias; piso industrial independente. Poços do E1 ({br(Z["pit_E1"])} m), do E3 ({br(Z["pit_E3"])} m) e das moegas 1 e 3 em concreto armado com impermeabilização por cristalização e dreno — verificar o nível do lençol freático na sondagem.</p>
<h2>Estrutura metálica</h2><p>Galpão com 5 pórticos (tesouras treliçadas de 15 m de vão sobre pilares metálicos), espaçamento de 5,25 m, contraventamento no plano da cobertura e nas empenas, terças em perfil formado a frio. Marquise de 6 m em balanço sustentada por tirantes ancorados nos pilares da fachada da Rua B. Plataformas e escadas em perfis laminados com piso de grade galvanizada.</p>
<h2>Estrutura de concreto e lajes</h2><p>Bloco social em concreto armado convencional (pilares, vigas e lajes), com laje de piso do 2º pavimento e laje de cobertura impermeabilizada. Bloco de torra/envase com pilares e vigas de concreto, fechamento em bloco de concreto e cobertura metálica leve. Passarela com laje maciça fina e caixilharia de alumínio.</p>
<h2>Cobertura</h2><p>Telha termoacústica em todo o industrial (conforto térmico e ruído de chuva menor), calhas generosas atrás das platibandas com extravasores, linha de vida na cumeeira do galpão para manutenção (NR-35).</p>
<h2>Pé-direito industrial</h2><p>{br(GALPAO_LIVRE)} m livres sob o banzo inferior. O ponto mais alto da linha é a cabeça do E3 (+{br(Z["E3_top"])} m); sobram {br(GALPAO_LIVRE-Z["E3_top"])} m para manutenção e para trocar o E3 por um modelo maior no futuro. Empilhamento de paletes até 2 m com folga para empilhadeira.</p>
<h2>Bases das máquinas</h2><p>Mesa densimétrica e classificadora (máquinas que vibram) sobre <b>blocos de inércia</b> independentes do piso, separados por junta com material elástico; Satake e catador sobre as plataformas, com amortecedores conforme o fabricante. Chumbadores químicos para fixação; nivelamento com graute.</p>
<h2>Plataformas, escadas e guarda-corpos</h2><p>Catador +2,00 m e Satake +2,40 m. Escadas fixas com degraus (inclinação entre 20° e 45°) e corrimão nos dois lados; guarda-corpo de 1,10 m com travessão intermediário e rodapé (NR-12). Escada da residência em U: 22 espelhos de 17,3 cm e pisos de 28 cm (fórmula de Blondel: 2 × 17,3 + 28 = 62,6 cm), largura de 1,20 m.</p>
<h2>Pisos</h2><p>Galpão: piso de concreto armado de alta resistência à abrasão, polido, com juntas serradas, apto a empilhadeira. Torra, envase e corredor: epóxi ou uretano antiderrapante, fácil de lavar. Social: porcelanato de grande formato.</p>
</div>''')

page('Instalações', f'''<div class="cols3">
<h2>Elétrica (NR-10)</h2><ul><li>Entrada de energia na Rua B; QGBT e CCM da linha na sala técnica, junto à Satake.</li>
<li><b>Carga instalada a levantar</b> pelas placas das máquinas existentes + torrador escolhido + compressor + exaustores + climatização. Se o torrador for elétrico de grande porte, a demanda pode exigir atendimento em média tensão com transformador próprio — consultar a CEMIG (normas de fornecimento ND-5.1 e ND-5.3) logo no início.</li>
<li>Inversores de frequência nos elevadores e na alimentação da mesa; partida e parada da linha em sequência (intertravamento).</li>
<li>Iluminação LED: galpão 300–500 lux, envase e CQ 500 lux, sala de prova com luz uniforme de alto IRC.</li><li>SPDA (para-raios) conforme NBR 5419 e aterramento equipotencial de todas as partes metálicas da linha (poeira).</li></ul>
<h2>Hidráulica</h2><ul><li>Água fria com reservatório no topo da torre (+8,60) e cisterna; água quente solar ou a gás para vestiários e residência.</li>
<li>Água filtrada por osmose na sala de prova e na sala de café.</li><li>Esgoto com caixa de gordura na copa e no refeitório; ralos sifonados nas áreas laváveis.</li>
<li>Águas pluviais das coberturas industriais (≈ 600 m²) para cisterna de reuso na limpeza do pátio e jardins (opcional).</li></ul>
<h2>Gás</h2><p>Central de GLP no pátio da Rua B, em abrigo ventilado, com acesso para o caminhão de abastecimento; tubulação aparente até a torra. Afastamentos e capacidade da central conforme ABNT NBR 13523 e projeto específico — com torrador elétrico, a central não é necessária.</p>
<h2>Ar comprimido</h2><p>Compressor de parafuso, secador e reservatório na sala técnica (fora do galpão, para reduzir ruído e poeira), com rede até a Satake. Vazão e pressão conforme a especificação da Satake.</p>
<h2>Exaustão da torra</h2><p>Chaminé em inox de parede dupla do ciclone até acima da cobertura do galpão; exaustores de parede/teto com <b>reposição de ar</b> (para não roubar ar do queimador). Se houver reclamação de fumaça e odor, prever pós-combustor (catalítico ou térmico).</p>
<h2>Aspiração de pó (rebeneficiamento)</h2><p>Captores no catador, na classificadora, na mesa densimétrica e nos pés e cabeças dos elevadores; dutos no alto da parede oeste até o filtro de mangas externo, no pátio da Rua B. Vazão por captor definida com os fabricantes das máquinas.</p>
<h2>Ventilação e climatização</h2><ul><li>Galpão: ventilação natural cruzada (faixas altas na frente e nos fundos) + exaustores eólicos.</li>
<li>Splits inverter com renovação de ar filtrado: hall, café, escritório, prova, amostras (com desumidificador), envase (pressão positiva) e residência.</li><li>Condensadoras sobre a laje do bloco social, longe da sala de prova.</li></ul>
</div>''')

page('Segurança, normas e riscos', f'''<div class="cols3">
<h2>Poeiras combustíveis</h2><p>A poeira de café verde, as cascas e a <b>película da torra</b> são combustíveis. Os pontos de maior risco são o filtro de mangas, as cabeças dos elevadores, os dutos de aspiração e o ciclone/chaminé do torrador.</p>
<ul><li>Filtro de mangas <b>fora do prédio</b>, com painel de alívio de explosão voltado para área sem circulação.</li><li>Classificação de áreas com poeira combustível (ABNT NBR IEC 60079-10-2) por profissional habilitado; motores e equipamentos elétricos adequados à zona.</li>
<li>Elevadores com sensor de rotação/desalinhamento de correia e portas de inspeção; ímã na entrada da linha para evitar faíscas por metal.</li><li>Aterramento equipotencial de moegas, bicas e dutos; limpeza programada para não acumular poeira em vigas e plataformas.</li>
<li>Torra: limpeza diária do ciclone e periódica da chaminé, alarme de temperatura, sistema de resfriamento/extinção por água no tambor, nada combustível perto da chaminé.</li></ul>
<h2>Incêndio (NR-23 e Corpo de Bombeiros de MG)</h2><p>Projeto de prevenção conforme as Instruções Técnicas do CBMMG para a ocupação mista (industrial, comercial e residencial): extintores por tipo de risco, iluminação de emergência, sinalização, alarme, rotas de fuga com saídas pela Rua A e pela Rua B, hidrantes se a área e a carga de incêndio exigirem. Paredes e porta corta-fogo isolando a torra.</p>
<h2>Máquinas (NR-12)</h2><ul><li>Proteções fixas em correias, polias e acionamentos; botões de parada de emergência ao longo da linha e nas plataformas.</li>
<li>Intertravamento: a linha parte de trás para a frente e para da frente para trás.</li><li>Plataformas com guarda-corpo, rodapé e escadas fixas; capacitação dos operadores e manuais em português.</li></ul>
<h2>Trabalho em altura (NR-35)</h2><p>Manutenção de cabeças de elevadores, moegas elevadas e cobertura: pontos de ancoragem, linha de vida na cumeeira, acesso por plataforma.</p>
<h2>Eletricidade (NR-10)</h2><p>Prontuário das instalações, diagramas, quadros com barreiras e sinalização, profissionais autorizados.</p>
<h2>Ergonomia e vestiários (NR-17 e NR-24)</h2><p>Sacas de 60 kg: despejo na grade a +1,00 m, ensaque sobre balança no piso, paletes movidos por paleteira ou empilhadeira, nunca carregados nas costas por longas distâncias. Vestiários separados por sexo, com chuveiros, armários e refeitório.</p>
<h2>Ruído e vibração</h2><ul><li>Compressor na sala técnica fechada; exaustor do filtro externo com atenuador.</li><li>Blocos de inércia sob as máquinas vibratórias, juntas entre o piso do galpão e o bloco de apoio.</li>
<li>Zona social a mais de 20 m do galpão, com o bloco de torra e o pátio-jardim no meio; paredes de bloco de concreto preenchido na divisa galpão/apoio.</li><li>Avaliação de ruído ocupacional após a montagem (protetor auricular na linha, se necessário).</li></ul>
</div>''')

# =========================================================================================== INVESTIMENTO
inv_rows = ''.join(f"<tr><td>{it['nome']}<div class='sm'>{it['base']}</div></td>" + ''.join(f"<td class='n'>{costs.brl(v)}</td>" for v in it['v']) + '</tr>' for it in costs.ITENS)
inv_rows += '<tr class="tot"><td>Subtotal de obra e sistemas</td>' + ''.join(f"<td class='n'>{costs.brl(v)}</td>" for v in costs.SUB) + '</tr>'
inv_rows += '<tr><td>Projetos executivos, aprovações e ART (5 % · 6,5 % · 8 %)</td>' + ''.join(f"<td class='n'>{costs.brl(v)}</td>" for v in costs.PROJ) + '</tr>'
inv_rows += '<tr><td>Contingência (10 %)</td>' + ''.join(f"<td class='n'>{costs.brl(v)}</td>" for v in costs.CONT) + '</tr>'
inv_rows += '<tr class="tot big"><td>Total estimado</td>' + ''.join(f"<td class='n'>{costs.brl(v)}</td>" for v in costs.TOTAL) + '</tr>'
inv_rows += f'<tr><td>Por m² construído ({br(costs.AREA_CONSTR,0)} m²)</td>' + ''.join(f"<td class='n'>R$ {br(v/costs.AREA_CONSTR,0)}/m²</td>" for v in costs.TOTAL) + '</tr>'
page('Estimativa preliminar de investimento', f'''<div class="grid-inv"><div><table class="tb inv"><tr><th>Setor</th><th class="n">Econômica</th><th class="n">Intermediária</th><th class="n">Sofisticada</th></tr>{inv_rows}</table></div>
<div class="small"><h3>Os três padrões</h3><p><b>Econômica:</b> mesmas áreas e mesma segurança; acabamentos simples, galpão em telha comum na base, envase semiautomático básico, fachada sem painéis especiais.</p>
<p><b>Intermediária (recomendada para o orçamento-alvo):</b> telha termoacústica, envase semiautomático completo com checkweigher, fachada com painéis e brises, climatização com renovação de ar.</p>
<p><b>Sofisticada:</b> pele de vidro e letreiros retroiluminados, envasadora automática, marcenaria e iluminação de projeto, pós-combustor na torra.</p>
<h3>Base de cálculo</h3><p>CUB/m² do Sinduscon-MG (abr/2025: GI {br(1238.72,0)}, CSL-8 {br(2292.76,0)}, R-1 {br(2818.52,0)} R$/m²) atualizado pela variação do R8-N até jun/2026 (R$ 2.548,33/m²), fator {br(costs.F_CUB,3)}. O CUB não inclui fundações especiais, instalações industriais, equipamentos, projetos nem BDI — por isso esses itens aparecem em linhas próprias.</p>
<h3>Fora da estimativa</h3><ul><li>Terreno, ITBI e escritura.</li><li><b>Torrador</b> (ver opções: de ≈ R$ 52 mil usado de 15 kg a ≈ R$ 330 mil novo de 60 kg nos anúncios consultados).</li><li>Máquinas existentes (só a remontagem está incluída).</li><li>Mobiliário solto, utensílios e decoração (exceto o técnico da prova).</li><li>Ligações da CEMIG/COPASA e eventual transformador.</li></ul>
<p class="sm">Precisão de estudo preliminar: ±25 %. Refazer com orçamento de construtoras da região sobre o projeto executivo.</p></div></div>''')

# =========================================================================================== 3D
def fig3(n, cap): return f'<figure><img src="{img64("3d_"+n+".jpg")}"/><figcaption>{cap}</figcaption></figure>'
page('Perspectivas 3D externas', '<div class="g3d">' + fig3('ext_rua_a', 'Fachada principal na Rua A: praça de acesso, hall de vidro, torre da escada com o símbolo e volume superior verde com o logotipo') +
     fig3('ext_aerea_a', 'Vista aérea pela Rua A: bloco social, pátio-jardim, bloco de torra/envase e galpão ao fundo') +
     fig3('ext_rua_b', 'Rua B: pátio de carga sob a marquise atirantada, portão de 5 × 5 m, filtro de mangas e logotipo no galpão') +
     fig3('ext_aerea_b', 'Vista aérea pela Rua B: cobertura do galpão, marquise e central de GLP') + '</div>')
page('Perspectivas 3D — setores em corte', '<div class="g3d">' + fig3('cut_social', 'Térreo social (paredes cortadas a 2,90 m): recepção, café, escritório, prova, amostras') +
     fig3('cut_resid', '2º pavimento: estar, duas suítes, lavanderia e terraço com pergolado') +
     fig3('cut_torra', 'Torra, envase e apoio: torra à esquerda, corredor técnico, envase e descanso à direita, vestiários ao fundo') +
     fig3('cut_galpao', 'Galpão de rebeneficiamento: linha completa, moegas, elevadores, plataformas e estoques') + '</div>')
page('Perspectivas 3D internas (1/2)', '<div class="g3d six">' + fig3('int_hall', 'Hall de recepção: painel da marca, balcão da secretária e espera') +
     fig3('int_cafe', 'Balcão da sala de café voltado para o hall') + fig3('int_prova', 'Sala de prova: mesa para 8 provadores e janela para o jardim') +
     fig3('int_escrit', 'Escritório: mesa principal e mesa de reunião junto às janelas') + fig3('int_torra', 'Sala de torrefação: envelope do torrador, chaminé, carregador e café verde') +
     fig3('int_envase', 'Envase: dosadora, seladora com codificador, mesa de encaixotamento') + '</div>')
page('Perspectivas 3D internas (2/2)', '<div class="g3d">' + fig3('int_galpao', 'Galpão: vista do corredor de empilhadeira para a linha (Satake e moegas à esquerda)') +
     fig3('int_estar', 'Residência: estar com brises de madeira na fachada') + fig3('int_suite2', 'Residência: suíte 2 com vista para o pátio-jardim') +
     '''<div class="next"><h3>Próximos passos</h3><ol><li>Consultar a prefeitura (recuos, taxa de ocupação, permeabilidade, uso misto) e o Corpo de Bombeiros.</li>
<li>Sondagem SPT e levantamento topográfico.</li><li>Medir as máquinas (plaquetas: dimensões, bocas, potências, pesos) e fixar as cotas da linha.</li>
<li>Definir a meta de volume torrado e escolher o torrador (3 cotações).</li><li>Consultar a CEMIG sobre a carga.</li><li>Contratar arquitetura e engenharia para o executivo, usando este caderno e o DXF como briefing.</li></ol>
<p class="sm">As imagens são de estudo de massa: volumes, aberturas, máquinas e móveis nas posições e medidas reais do projeto; texturas e iluminação são simplificadas.</p></div></div>''')

# =========================================================================================== HTML/PDF
CSS = f'''
@font-face{{font-family:Inter;font-weight:400;src:url('file://{FF}Inter-Regular.ttf')}}
@font-face{{font-family:Inter;font-weight:500;src:url('file://{FF}Inter-Medium.ttf')}}
@font-face{{font-family:Inter;font-weight:600;src:url('file://{FF}Inter-SemiBold.ttf')}}
@font-face{{font-family:Inter;font-weight:700;src:url('file://{FF}Inter-SemiBold.ttf')}}
@font-face{{font-family:Playfair;font-weight:500;src:url('file://{FF}PlayfairDisplay-Medium.ttf')}}
@font-face{{font-family:Playfair;font-weight:700;src:url('file://{FF}PlayfairDisplay-Bold.ttf')}}
@font-face{{font-family:Playfair;font-weight:600;font-style:italic;src:url('file://{FF}PlayfairDisplay-SemiBoldItalic.ttf')}}
@page{{size:420mm 297mm;margin:0}}
:root{{--v:#1C2719;--v2:#253422;--cr:#F4F1EA;--au:#B98543;--sa:#6F8266;--be:#D6C9B8;--ink:#1d211c;--mut:#5e655b;--line:#d9d2c4}}
*{{box-sizing:border-box}} body{{margin:0;font-family:Inter;color:var(--ink);-webkit-print-color-adjust:exact;print-color-adjust:exact}}
.pg{{width:420mm;height:297mm;position:relative;overflow:hidden;page-break-after:always;background:#fff}}
.hd{{position:absolute;left:12mm;right:12mm;top:8mm;height:12mm;display:flex;align-items:flex-end;justify-content:space-between;border-bottom:.4mm solid var(--v2);padding-bottom:2mm}}
.hd .t{{font:700 17pt Playfair;color:var(--v2)}} .hd .p{{font:600 8pt Inter;letter-spacing:.14em;text-transform:uppercase;color:var(--au)}}
.bd{{position:absolute;left:12mm;right:12mm;top:24mm;bottom:15mm}}
.ft{{position:absolute;left:12mm;right:12mm;bottom:6mm;height:7mm;display:grid;grid-template-columns:2.2fr 1fr 1fr 1fr .8fr;border-top:.3mm solid var(--line);font-size:7pt;color:var(--mut);align-items:center}}
.ft b{{color:var(--ink);font-weight:600}}
h2{{font:700 13pt Playfair;color:var(--v2);margin:0 0 2mm}} h3{{font:600 9pt Inter;color:var(--au);letter-spacing:.06em;text-transform:uppercase;margin:3mm 0 1.5mm}}
p,li{{font-size:9pt;line-height:1.45}} p{{margin:0 0 2mm}} ul,ol{{margin:0 0 2mm;padding-left:5mm}} li{{margin:0 0 .8mm}}
.cols3{{column-count:3;column-gap:9mm;column-fill:balance}} .cols3 h2{{break-after:avoid}} .cols3 li,.cols3 p{{break-inside:avoid-column}}
.grid2{{display:grid;grid-template-columns:1fr 1fr;gap:8mm}} .grid3{{display:grid;grid-template-columns:repeat(3,1fr);gap:8mm}}
.grid-plan{{display:grid;grid-template-columns:auto 1fr;gap:8mm;align-items:start}} .grid-prova{{display:grid;grid-template-columns:auto auto 1fr;gap:6mm;align-items:start}}
.grid-inv{{display:grid;grid-template-columns:1.55fr 1fr;gap:8mm}}
.side{{font-size:8.5pt}} .small p,.small li{{font-size:8.3pt}} .sm{{font-size:7.6pt;color:var(--mut)}}
.fig{{text-align:center}} .fig svg{{display:inline-block;max-width:100%;height:auto}} .cap{{font-size:7.8pt;color:var(--mut);margin:1mm 0 3mm}}
.flow svg{{width:100%;height:auto}}
.leg{{list-style:none;padding:0;margin:0 0 2mm;font-size:8pt}} .leg li{{display:flex;gap:2mm;font-size:8pt;margin:0 0 .6mm;line-height:1.3}}
.leg b{{flex:none;width:5.5mm;height:5.5mm;border-radius:50%;border:.3mm solid var(--au);font-size:7pt;display:inline-flex;align-items:center;justify-content:center}}
.flows{{list-style:none;padding:0}} .flows li{{display:flex;align-items:center;gap:2mm;font-size:8.3pt}} .ln{{display:inline-block;width:10mm;height:1.2mm;border-radius:1mm}}
.tb{{border-collapse:collapse;width:100%;font-size:8.4pt;margin:0 0 3mm}} .tb th{{text-align:left;font-weight:600;color:var(--v2);border-bottom:.4mm solid var(--v2);padding:1.3mm 1.5mm;font-size:7.8pt}}
.tb td{{border-bottom:.2mm solid var(--line);padding:1.1mm 1.5mm;vertical-align:top}} .tb .n{{text-align:right;white-space:nowrap}} .tb.sm td,.tb.sm th{{font-size:7.6pt;padding:.8mm 1.2mm}}
.tb tr.tot td{{font-weight:600;border-top:.3mm solid var(--v2)}} .tb tr.big td{{font-size:10pt;background:#f4f1ea}} .tb.inv td{{font-size:8.2pt}}
.sw{{display:inline-block;width:3mm;height:3mm;margin-right:2mm;border:.2mm solid #999;vertical-align:-.4mm}}
.warn{{background:#fbf3e6;border:.3mm solid #ecd6ae;border-radius:2mm;padding:2.5mm 3mm;font-size:8.5pt;margin:3mm 0;break-inside:avoid}}
.card{{border:.3mm solid var(--line);border-radius:2mm;padding:3mm 4mm}} .card svg{{width:100%;height:auto;max-height:70mm}}
.dwg .steel{{fill:#eef0ea;stroke:var(--v2);stroke-width:1.6}} .dwg .thin{{stroke:var(--v2);stroke-width:.8;stroke-dasharray:4 3}}
.dwg .gate{{fill:var(--au);stroke:#8a6230}} .dwg .door{{fill:#fff;stroke:var(--v2);stroke-width:1}} .dwg .lvl{{stroke:#4a7bd0;stroke-width:1;stroke-dasharray:6 3}}
.dwg .dim{{stroke:#777;stroke-width:.8}} .dwg .dt{{font-size:11px;fill:#444;text-anchor:middle;font-family:Inter}} .dwg .ang{{font-size:11px;fill:var(--au);font-weight:600;font-family:Inter}} .dwg .vt{{font-size:11px;fill:var(--mut);text-anchor:middle;font-family:Inter}}
.g3d{{display:grid;grid-template-columns:1fr 1fr;gap:5mm 6mm}} .g3d figure{{margin:0}} .g3d img{{width:100%;height:113mm;object-fit:cover;border-radius:1.5mm;display:block}}
.g3d.six{{grid-template-columns:repeat(3,1fr)}} .g3d.six img{{height:110mm}} figcaption{{font-size:8pt;color:var(--mut);margin-top:1.2mm}}
.next{{background:var(--cr);border-radius:2mm;padding:4mm 5mm}}
.toc li{{font-size:9pt}}
.capa{{background:var(--v)}} .capa .bd{{top:12mm;bottom:12mm}} .cover{{height:100%;display:flex;flex-direction:column;justify-content:space-between;color:var(--cr)}}
.cv-logo{{height:30mm}} .cover h1{{font:700 46pt/1.05 Playfair;margin:4mm 0}} .cover h1 em{{font-style:italic;font-weight:600;color:var(--au)}}
.cover .tag{{font:600 9pt Inter;letter-spacing:.16em;text-transform:uppercase;color:var(--au)}} .cv-sub{{font-size:12pt;color:var(--be);line-height:1.5}}
.cv-bot{{display:grid;grid-template-columns:1.6fr 1fr;gap:10mm;align-items:end}} .cv-diag{{background:#f4f1ea;border-radius:2mm;padding:3mm}} .cv-diag svg{{width:100%;height:auto}}
.cv-meta{{display:grid;grid-template-columns:1fr 1fr;gap:4mm;font-size:9pt;color:var(--be)}} .cv-meta b{{display:block;color:var(--au);font-weight:600;font-size:8pt;letter-spacing:.08em;text-transform:uppercase}}
'''
def html():
    out = []
    N = len(PAGES)
    for i, p in enumerate(PAGES, 1):
        if p['cls'] == 'capa':
            out.append(f'<section class="pg capa"><div class="bd">{p["body"]}</div></section>'); continue
        out.append(f'''<section class="pg"><div class="hd"><div class="t">{p["title"]}</div><div class="p">Nova sede Ornatto Cafés Especiais{(" · " + p["prancha"]) if p["prancha"] else ""}</div></div>
<div class="bd">{p["body"]}</div>
<div class="ft"><div><b>Nova sede Ornatto Cafés Especiais</b> · Capelinha – MG · estudo preliminar, não usar para obra</div><div>Prancha <b>{p["prancha"] or "—"}</b></div><div>Escala <b>{p["escala"] or "indicada"}</b></div><div>{DATA} · Rev. 0</div><div>folha <b>{i}/{N}</b></div></div></section>''')
    return f'<!doctype html><html lang="pt-BR"><head><meta charset="utf-8"><style>{CSS}</style></head><body>{"".join(out)}</body></html>'

async def main():
    open('/home/claude/sede/out/caderno.html', 'w').write(html())
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page()
        await pg.goto('file:///home/claude/sede/out/caderno.html'); await pg.evaluate('document.fonts.ready'); await pg.wait_for_timeout(800)
        await pg.pdf(path='/home/claude/sede/out/Ornatto_Nova_Sede_Estudo_Preliminar.pdf', width='420mm', height='297mm', print_background=True, prefer_css_page_size=True)
        await b.close()
    print(len(PAGES), 'páginas')
if __name__ == '__main__':
    asyncio.run(main())
