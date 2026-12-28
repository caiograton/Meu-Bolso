"""Testes de regressão do app (um por bug corrigido e confirmado no celular).

Uso:  python3 tests/regressao/rodar.py            (todos)
      python3 tests/regressao/rodar.py v0292      (só os de um arquivo)
      python3 tests/regressao/rodar.py balao      (só os que têm "balao" no nome)
Precisa de: pip install playwright  (e um Chrome/Chromium; CHROME=/caminho para escolher).
Cada teste abre o index.html da raiz do repositório num celular simulado (412×892, toque),
com os dados zerados, e falha com AssertionError se o bug voltar.
"""
import asyncio, importlib.util, os, sys, glob, traceback
from playwright.async_api import async_playwright

AQUI = os.path.dirname(os.path.abspath(__file__))
APP = 'file://' + os.path.abspath(os.path.join(AQUI, '..', '..', 'index.html')) + '?nosplash'

# app pronto para usar: termos aceitos, primeiro dia concluído, sem balões de boas-vindas
PRONTO = ("lgAccept();OB={st:7,done:1,wel:0,ph:'E',ft:'s',pp:{n:1},fs2:{}};obSave();"
          "document.querySelectorAll('#ob,#obwel,.gmov,#rmsh,#tpsh').forEach(x=>x.remove());render()")
CARTAO = ("KC.c=[{id:1,bk:'Nubank',nk:'',br:'m',fin:'4821',lim:3000,fc:28,vc:5,col:'#7B1F2A',pm:'c',x:0,at:1}];"
          "KC.b=[];KC.p={};KC.n=50;")


class H:
    """Ajudantes passados a cada teste."""
    def __init__(s, pg, cdp):
        s.pg, s.cdp = pg, cdp
    async def E(s, js):
        return await s.pg.evaluate(js)
    async def espera(s, ms):
        await s.pg.wait_for_timeout(ms)
    async def pronto(s, extra=''):
        await s.espera(1300)
        await s.E(PRONTO)
        if extra:
            await s.E(extra)
        await s.espera(300)
    async def arrasta(s, x0, y0, x1, y1, passos=10, soltar=True):
        await s.cdp.send('Input.dispatchTouchEvent', {'type': 'touchStart', 'touchPoints': [{'x': x0, 'y': y0}]})
        for i in range(1, passos + 1):
            await s.cdp.send('Input.dispatchTouchEvent', {'type': 'touchMove', 'touchPoints': [{'x': x0 + (x1 - x0) * i / passos, 'y': y0 + (y1 - y0) * i / passos}]})
            await s.espera(16)
        if soltar:
            await s.solta()
    async def solta(s):
        await s.cdp.send('Input.dispatchTouchEvent', {'type': 'touchEnd', 'touchPoints': []})
    async def toca(s, sel):
        """Toque de dedo no meio do elemento (rola até ele antes)."""
        c = await s.pg.evaluate("(q=>{var e=document.querySelector(q);if(!e)return null;e.scrollIntoView({block:'center'});var r=e.getBoundingClientRect();return [r.left+r.width/2,r.top+r.height/2]})(%r)" % sel)
        assert c, 'não achei ' + sel
        await s.espera(150)
        await s.pg.touchscreen.tap(c[0], c[1])


async def roda_um(p, nome, fn, chrome):
    tema = getattr(fn, 'tema', 'light'); lingua = getattr(fn, 'lingua', 'pt-BR')
    b = await p.chromium.launch(executable_path=chrome, args=['--no-sandbox', '--allow-file-access-from-files', '--disable-features=OverscrollHistoryNavigation'])
    try:
        c = await b.new_context(viewport=dict(width=412, height=892), device_scale_factor=1, has_touch=True, is_mobile=True, locale=lingua, timezone_id='Europe/Dublin')
        await c.add_init_script("(function(){if(sessionStorage.getItem('seeded'))return;sessionStorage.setItem('seeded','1');localStorage.clear();localStorage.setItem('tema','%s')})()" % tema)
        pg = await c.new_page()
        erros = []
        pg.on('pageerror', lambda e: erros.append(str(e)))
        await pg.goto(APP)
        await pg.wait_for_function("typeof HELP!=='undefined'", timeout=10000)  # espera o app terminar de abrir
        h = H(pg, await c.new_cdp_session(pg))
        await fn(h)
        assert not erros, 'erro de JavaScript: ' + erros[0]
    finally:
        await b.close()


async def main():
    filtro = sys.argv[1] if len(sys.argv) > 1 else ''
    chrome = os.environ.get('CHROME') or (('/usr/bin/google-chrome') if os.path.exists('/usr/bin/google-chrome') else None)
    testes = []
    for arq in sorted(glob.glob(os.path.join(AQUI, 'v*.py'))):
        spec = importlib.util.spec_from_file_location(os.path.basename(arq)[:-3], arq)
        m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
        for k in sorted(vars(m)):
            if k.startswith('t_'):
                nome = m.__name__ + '.' + k
                if filtro in nome:
                    testes.append((nome, getattr(m, k)))
    falhas = 0
    async with async_playwright() as p:
        for nome, fn in testes:
            try:
                await roda_um(p, nome, fn, chrome)
                print('ok     ', nome)
            except Exception as e:
                falhas += 1
                print('FALHOU ', nome, '—', (str(e) or type(e).__name__).splitlines()[0])
                if os.environ.get('DETALHE'):
                    traceback.print_exc()
    print('\n%d testes, %d falharam' % (len(testes), falhas))
    sys.exit(1 if falhas else 0)

if __name__ == "__main__":
    asyncio.run(main())
