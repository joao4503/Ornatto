# Nova sede Ornatto — estudo preliminar

Projeto da nova sede em Capelinha (dois lotes 15 × 36 m fundo com fundo = 15 × 72 m).
Tudo sai de um único modelo geométrico (`model.py`): plantas, cortes, fachadas, 3D, DXF e o caderno em PDF.

- `model.py` — terreno, blocos, ambientes, aberturas, mobiliário, linha de rebeneficiamento (moegas, elevadores, bicas a 45°), quadro de áreas
- `draw.py`, `draw2.py`, `draw3.py` — plantas (escala real), fachadas, cortes, implantação, cobertura, fluxogramas, corte da linha
- `scene_data.py` + `render.html` + `render3d.py` — perspectivas 3D (three.js, mesmo modelo)
- `costs.py` — estimativa por setor em 3 padrões (CUB-MG atualizado)
- `build.py` — gera `saida/Ornatto_Nova_Sede_Estudo_Preliminar.pdf` (A3, 31 folhas)
- `dxf_out.py` — gera `saida/Ornatto_Nova_Sede_Plantas.dxf` (metros)

Ordem: `python3 scene_data.py && python3 render3d.py && python3 build.py && python3 dxf_out.py`
(precisa de playwright, ezdxf e three.js em `node_modules`).

Estudo preliminar: não usar para obra. Executivo com ART/RRT.
