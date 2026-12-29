"""As 30 moedas: lista com pesquisa, símbolos, cotação, país e voz (0.2.181)."""
from v02177 import abre

VIS = "[].filter.call(document.querySelectorAll('#ofcu .cu-r'),function(b){return !b.hidden}).map(function(b){return b.dataset.c})"


async def t_pesquisa_na_lista(h):
    await abre(h); await h.E("openSheet();Q('bfcu').click();0"); await h.espera(300)
    assert len(await h.E(VIS)) == 30 and (await h.E(VIS))[0] == await h.E('moeda'), 'a moeda do app vem primeiro'
    for q, c in (('złoty', 'PLN'), ('ZLOTY', 'PLN'), ('zł', 'PLN'), ('pln', 'PLN'), ('polônia', 'PLN'), ('suecia', 'SEK'), ('r$', 'BRL')):
        await h.pg.fill('#ofcu .cu-q', q); assert await h.E(VIS) == [c], '%s: %s' % (q, await h.E(VIS))
    await h.pg.fill('#ofcu .cu-q', 'xyz'); assert await h.E("[%s.length,document.querySelector('#ofcu .cu-0').hidden]" % VIS) == [0, False]
    await h.pg.fill('#ofcu .cu-q', 'polonia'); await h.pg.tap('#ofcu [data-v=PLN]'); assert await h.E("[Q('fcu').value,Q('bvfcu').textContent,Q('ofcu').hidden]") == ['PLN', 'PLN', True]
    await h.E("Q('bfcu').click();0"); assert len(await h.E(VIS)) == 30, 'a pesquisa anterior não pode ficar'


async def t_moeda_do_app(h):
    await abre(h); await h.E("window.TR=function(c){Q('moeda').value=c;Q('moeda').onchange();var o=Q('k94c');if(o)o.querySelector('.gn-2').click()};TR('PLN');0")
    assert (await h.E("[SYM(),fmtC(1234.5,'PLN'),fmtC(1,'SEK'),localStorage.getItem('moeda')]")) == ['zł', 'zł\u00a01.234,50', 'SEK\u00a01,00', 'PLN']
    await h.E("TR('SEK');0"); assert await h.E("SYM()") == 'kr'
    assert await h.E("['PL','CA','BR','IE'].map(function(n){PF.nac=n;nacCur();var o=Q('k94c');if(o)o.querySelector('.gn-2').click();return moeda})") == ['PLN', 'CAD', 'BRL', 'EUR']


async def t_cotacao_com_casas_suficientes(h):
    await abre(h); await h.E("moeda='EUR';openSheet();0")
    assert await h.E("[['PLN',.2351],['JPY',.006121],['IDR',.0000526],['GBP',1.149]].map(function(x){Q('fcu').value=x[1]&&x[0];return fmtR(x[1])})") == ['0,2351', '0,006121', '0,00005260', '1,15']
    await h.E("Q('fcu').value='IDR';Q('fcu').onchange();Q('frt').value='5260';Q('frt').oninput();0"); assert abs(await h.E("rateOf()") - .0000526) < 1e-9


async def t_cotacoes_sem_o_lev(h):
    await abre(h); assert await h.E("(function(){COT.seg=0;COT.q='polonia';var a=cotResults();COT.q='BGN';var b=cotResults();COT.q='';return[/PLN/.test(a),/BGN/.test(b),CURRG.BG]})()") == [True, False, 'EUR']


async def t_voz(h):
    await abre(h)
    for l, t, r in (('pt', '50 złotych mercado', 'PLN'), ('pt', '20 dólares canadenses café', 'CAD'), ('pt', '15 euros real madrid', 'EUR'), ('en', '200 norwegian kroner lunch', 'NOK'), ('de', '20 kanadische dollar', 'CAD'), ('pl', '200 koron czeskich obiad', 'CZK'), ('ja', '100ドル ランチ', 'USD'), ('pt', '30 reais pão', 'BRL')):
        assert await h.E("vcParse('%s','%s').cur" % (t, l)) == r, t
    assert await h.E("vcParse('20 dólares canadenses café','pt').desc") == 'Café'


async def t_pdf_troca_simbolo_sem_letra(h):
    await abre(h); assert await h.E("xClean('₹ 10 · 5 ₺ · zł 3')") == 'INR 10 · 5 TRY · zł 3'


def _abre_em(l):
    # a lista de moedas não pode ser montada antes de as traduções existirem: o app não abria fora do português
    async def t(h):
        await h.pronto(''); assert await h.E("typeof HELP!=='undefined'&&LOC.slice(0,2)==='%s'" % l[:2]), 'o app não abriu em ' + l
        await h.E("openSheet();Q('bfcu').click();0"); assert await h.E("document.querySelectorAll('#ofcu .cu-r').length") == 30
    t.lingua = l
    return t


for _l in ('en-US', 'es-MX', 'ja-JP', 'de-DE', 'fr-FR', 'pl-PL', 'it-IT', 'pt-PT'):
    globals()['t_abre_em_' + _l[:2] + _l[3:]] = _abre_em(_l)


async def t_editar_mantem_a_moeda(h):
    # confirmado pelo Caio em 28/12/2026: editar um gasto de 100 zł e salvar virava € 100
    await abre(h)
    for c in ('PLN', 'ARS'):   # ARS está fora das 30, mas chega pelos avisos do banco
        r = await h.E("""(function(){var e=entries[0];e.cc='%s';e.rate=.2357;e.val=100;render();openSheet(e.id);var f=Q('fcu').value;Q('save').click();return[f,entries[0].cc,entries[0].val,entries[0].rate]})()""" % c)
        assert r == [c, c, 100, .2357], 'a moeda se perdeu ao editar: %s' % r
