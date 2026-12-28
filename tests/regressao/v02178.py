"""Trocar categoria com o teclado aberto, botão de voltar por etapas e barra invertida (0.2.178)."""
from v02177 import abre


async def nova(h, w=384, alt=775, kb=463):
    await h.pg.set_viewport_size(dict(width=w, height=alt)); await abre(h)
    await h.E("msSet({1:1});msDo('cat');var C=document.querySelectorAll('#msc [data-mc=c]');C[C.length-1].click();document.querySelector('#msc [data-mc=new]').click();0")
    await h.pg.fill('#msni', 'Voar'); await h.pg.set_viewport_size(dict(width=w, height=kb)); await h.espera(500)


VE = "[!!Q('msc'),!!Q('msni'),!!MS,document.activeElement===Q('msni')&&!!Q('msni')]"


async def t_barra(h):
    await abre(h); await h.E("msSet({1:1});0")
    assert await h.E("[].map.call(document.querySelectorAll('#msb [data-ms]'),function(b){return b.textContent})") == ['×', 'Marcar todos', 'Trocar categoria', 'Apagar']


async def t_tudo_visivel_com_teclado(h):
    for w, a, k, fs in ((384, 775, 463, 1), (360, 616, 366, 1), (360, 616, 366, 1.36)):
        await nova(h, w, a, k); await h.E("setFs('%s');0" % fs); await h.E("dispatchEvent(new Event('resize'));0"); await h.espera(400)
        r = await h.E("""(function(){var v=function(e){var r=e.getBoundingClientRect();return r.bottom<=innerHeight&&e.contains(document.elementFromPoint(r.left+r.width/2,r.top+4))&&e.contains(document.elementFromPoint(r.left+r.width/2,r.bottom-4))};
          return[Q('msc').querySelector('h3').getBoundingClientRect().top>0,v(Q('msni')),v(document.querySelector('#msc [data-mc=add]')),[].every.call(document.querySelectorAll('#msc .tgsw button'),v)]})()""")
        assert r == [True] * 4, 'coberto em %dx%d letra %s: %s' % (w, k, fs, r)


async def t_cor_nao_fecha_o_teclado(h):
    await nova(h); await h.pg.locator('#msc .tgsw button').nth(3).tap(); await h.espera(100)
    assert await h.E("[document.activeElement===Q('msni'),Q('msni').value,!!QC.sc]") == [True, 'Voar', True]
    await h.pg.tap('#msc [data-mc=add]'); assert 'Voar' in await h.E("document.querySelector('#msc .ms-s.on').textContent")


async def t_voltar_por_etapas(h):
    await nova(h); await h.E("goBack();0"); assert await h.E(VE) == [True, True, True, False], 'o primeiro voltar só fecha o teclado'
    assert await h.E("Q('msni').value") == 'Voar'
    await h.pg.set_viewport_size(dict(width=384, height=775)); await h.espera(400)
    await h.E("goBack();0"); assert await h.E(VE) == [True, False, True, False], 'o segundo fecha só o campo'
    await h.E("goBack();0"); assert await h.E(VE) == [False, False, True, False]
    await h.E("goBack();0"); assert await h.E("MS===null")
