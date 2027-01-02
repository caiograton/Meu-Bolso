"""Trocar categoria com o teclado aberto, botão de voltar por etapas e barra invertida (0.2.178)."""
from v02177 import abre


async def nova(h, w=384, alt=775, kb=463):
    await h.pg.set_viewport_size(dict(width=w, height=alt)); await abre(h)
    await h.E("msSet({1:1});msDo('ed');document.querySelector('#mse [data-v=cat]').click();var C=document.querySelectorAll('#msc [data-mc=c]');C[C.length-1].click();document.querySelector('#msc [data-mc=new]').click();0")
    await h.pg.fill('#msni', 'Voar'); await h.pg.set_viewport_size(dict(width=w, height=kb)); await h.espera(500)


VE = "[!!Q('msc'),!!Q('msni'),!!MS,document.activeElement===Q('msni')&&!!Q('msni')]"


async def t_barra(h):
    await abre(h); await h.E("msSet({1:1});0")
    assert await h.E("[].map.call(document.querySelectorAll('#msb [data-ms]'),function(b){return b.textContent})") == ['×', 'Marcar todos', 'Editar', 'Apagar']


async def t_tudo_visivel_com_teclado(h):
    for w, a, k, fs in ((384, 775, 463, 1), (360, 616, 366, 1), (360, 616, 366, 1.36)):
        await nova(h, w, a, a); await h.E("setFs('%s');0" % fs); await h.pg.set_viewport_size(dict(width=w, height=k)); await h.espera(600)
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
    assert await h.E("!!Q('mse')"), 'volta para a janela Editar'
    await h.E("goBack();0"); assert await h.E("!Q('mse')&&MS!==null")
    await h.E("goBack();0"); assert await h.E("MS===null")


async def t_cor_personalizada(h):
    # cpSet existia duas vezes (cor e comprovante): o editor de cor não abria em nenhuma tela
    await nova(h); await h.pg.set_viewport_size(dict(width=384, height=775)); await h.espera(400); await h.pg.tap('#msc .sw.cust'); await h.espera(400)
    assert await h.E("isOpen('cpk')") and await h.E("Q('cpk').contains(document.elementFromPoint(190,600))"), 'o editor não abriu por cima do cartão'
    await h.E("goBack();0"); assert await h.E("!isOpen('cpk')&&Q('msni').value==='Voar'"), 'voltar deve fechar só o editor'
    await h.pg.tap('#msc .sw.cust'); await h.E("Q('cphex').value='123456';Q('cphex').oninput();Q('cpok').click();0"); assert (await h.E("QC.sc")).lower() == '#123456'
    await h.pg.tap('#msc [data-mc=add]'); assert (await h.E("SCOL[Object.keys(SCOL).filter(function(k){return/Voar$/.test(k)})[0]]")).lower() == '#123456'


async def t_nenhuma_funcao_repetida(h):
    import re, collections, os
    s = open(os.path.join(os.path.dirname(__file__), '..', '..', 'index.html'), encoding='utf-8').read()
    r = [k for k, v in collections.Counter(re.findall(r'\nfunction ([\w$]+)\(', s)).items() if v > 1]
    assert not r, 'funções com o mesmo nome: %s' % r
