import asyncio, base64, json, sys
from playwright.async_api import async_playwright
ROOF = ['roofS', 'roofT', 'roofG', 'roofL', 'tower']
V = {
 'ext_rua_a':   dict(cam=[19.5, -14.0, 1.7], tgt=[5.5, 9.0, 4.6], fov=50),
 'ext_aerea_a': dict(cam=[34.0, -24.0, 30.0], tgt=[7.0, 30.0, 0.0], fov=40),
 'ext_rua_b':   dict(cam=[-4.0, 88.0, 1.7], tgt=[8.5, 62.0, 5.0], fov=50, sun=[-25, 45, -110]),
 'ext_aerea_b': dict(cam=[-24.0, 100.0, 34.0], tgt=[7.5, 42.0, 0.0], fov=40, sun=[-25, 45, -110]),
 'cut_social':  dict(cam=[26.0, -3.0, 21.0], tgt=[6.4, 12.8, 0.0], fov=40, hide=ROOF + ['slab1', 'ceil', 'wS', 'floorS', 'furnS', 'glassS', 'roofG'], cut={'wT': 2.9, 'glassT': 2.9, 'ext': 3.25}),
 'cut_resid':   dict(cam=[26.0, -2.0, 24.0], tgt=[6.4, 12.8, 3.8], fov=40, hide=['roofS', 'tower', 'roofG', 'roofT'], cut={'wS': 6.3, 'glassS': 6.3, 'ext': 6.3}),
 'cut_torra':   dict(cam=[26.0, 20.0, 23.0], tgt=[7.0, 32.5, 0.0], fov=40, hide=ROOF + ['ceil', 'slab1', 'wS', 'floorS', 'furnS', 'glassS'], cut={'wT': 3.0, 'glassT': 3.0, 'ext': 3.0}),
 'cut_galpao':  dict(cam=[27.0, 70.0, 20.0], tgt=[5.0, 52.5, 0.5], fov=42, hide=['roofG', 'roofT', 'roofS', 'tower'], cut={'wT': 3.2, 'glassT': 3.2, 'ext': 3.0}),
 'int_hall':    dict(cam=[7.75, 5.55, 1.6], tgt=[3.6, 12.6, 1.35], fov=72, interior=True, lights=[[5.5, 8.5, 3.0, 18], [5.5, 12.0, 3.0, 14]]),
 'int_cafe':    dict(cam=[3.7, 12.9, 1.6], tgt=[12.0, 12.6, 1.15], fov=70, interior=True, lights=[[10.5, 12.8, 3.0, 16], [5.5, 9.0, 3.0, 12]]),
 'int_prova':   dict(cam=[6.45, 14.0, 1.65], tgt=[1.4, 19.2, 0.9], fov=72, interior=True, lights=[[3.4, 18.2, 2.9, 16], [4.5, 15.2, 2.9, 12]]),
 'int_escrit':  dict(cam=[8.6, 10.3, 1.6], tgt=[11.8, 5.8, 1.0], fov=72, interior=True, lights=[[10.4, 7.8, 2.8, 16]]),
 'int_torra':   dict(cam=[6.4, 36.6, 1.75], tgt=[1.8, 29.2, 1.3], fov=72, interior=True, lights=[[3.4, 31.0, 5.5, 26], [3.4, 35.0, 5.5, 20]]),
 'int_envase':  dict(cam=[8.6, 26.9, 1.7], tgt=[13.8, 31.0, 0.9], fov=72, interior=True, lights=[[11.5, 29.2, 3.0, 18]]),
 'int_galpao':  dict(cam=[7.2, 43.0, 1.75], tgt=[2.6, 55.5, 2.8], fov=70, interior=True, lights=[[7.5, 47, 7.5, 40], [7.5, 55, 7.5, 40], [7.5, 61, 7.5, 30]]),
 'int_estar':   dict(cam=[7.9, 11.35, 5.4], tgt=[3.2, 5.4, 4.9], fov=72, interior=True, lights=[[5.5, 8.0, 6.4, 16]]),
 'int_suite2':  dict(cam=[7.3, 19.6, 5.4], tgt=[12.2, 15.6, 4.3], fov=72, interior=True, lights=[[9.8, 16.5, 6.4, 16]]),
 'int_amostras': dict(cam=[2.35, 16.35, 1.6], tgt=[0.3, 14.0, 1.1], fov=80, interior=True, lights=[[1.3, 15.1, 2.6, 10]]),
 'int_lab':     dict(cam=[3.15, 26.75, 1.6], tgt=[0.4, 23.5, 1.0], fov=78, interior=True, lights=[[1.7, 25.0, 2.9, 12]]),
 'int_refeit':  dict(cam=[6.55, 26.75, 1.6], tgt=[3.8, 23.6, 1.0], fov=78, interior=True, lights=[[5.1, 25.0, 2.9, 12]]),
 'int_descanso': dict(cam=[8.6, 32.2, 1.7], tgt=[13.5, 36.2, 1.2], fov=76, interior=True, lights=[[11.6, 34.4, 3.1, 16]]),
 'int_expedicao': dict(cam=[8.6, 26.3, 1.7], tgt=[14.2, 23.6, 1.0], fov=76, interior=True, lights=[[11.6, 24.8, 3.1, 14]]),
 'int_vestiario': dict(cam=[8.6, 38.3, 1.7], tgt=[14.6, 38.2, 1.0], fov=76, interior=True, lights=[[11.6, 38.2, 2.6, 12]]),
 'int_suite1':  dict(cam=[8.6, 11.2, 5.4], tgt=[11.6, 6.0, 4.3], fov=76, interior=True, lights=[[10.5, 8.0, 6.4, 14]]),
 'int_terraco': dict(cam=[6.4, 13.4, 5.45], tgt=[1.0, 19.6, 4.6], fov=74)
}
import subprocess, time
async def main(names):
    srv = subprocess.Popen(['python3', '-m', 'http.server', '8765', '--bind', '127.0.0.1'], cwd='/home/claude/sede', stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(1)
    async with async_playwright() as p:
        b = await p.chromium.launch(args=['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--allow-file-access-from-files'])
        pg = await b.new_page(viewport={'width': 2000, 'height': 1250})
        pg.on('console', lambda m: print('console:', m.text) if 'rror' in m.text else None)
        pg.on('pageerror', lambda e: print('err:', e))
        await pg.goto('http://127.0.0.1:8765/render.html')
        await pg.wait_for_function('window.ready===true', timeout=180000)
        for n in names:
            d = await pg.evaluate('(o)=>window.shot(o)', V[n])
            open(f'img/3d_{n}.jpg', 'wb').write(base64.b64decode(d.split(',')[1])); print('ok', n, flush=True)
        await b.close()
    srv.kill()
asyncio.run(main(sys.argv[1:] or list(V)))
