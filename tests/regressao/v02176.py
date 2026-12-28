"""Extrato só do que foi encontrado: alavanca, animação, documentos com os filtros e coluna Descrição (0.2.176)."""
from v02174 import BASE

VE = "[!Q('exfw').hidden,Q('exfs').getAttribute('aria-checked'),Q('extw').hidden,Q('expw').hidden]"


async def abre(h, filtro):
    await h.pronto(BASE); await h.E("BF=Object.assign({q:''}," + filtro + ");render();0"); await h.pg.click('.bf-b .exic'); await h.espera(300)


async def t_alavanca_liga_e_desliga(h):
    await abre(h, "{c:'Custos Fixos'}")
    assert await h.E(VE) == [True, 'true', True, True] and await h.E("Q('exft').textContent") == 'Custos Fixos'
    assert (await h.E("Q('exinfo').textContent")).replace('\u00a0', ' ') == '3 lançamentos · −€ 1.383,10'
    await h.E("Q('exfs').click();Q('exfs').click();0"); await h.espera(500)   # toque duplo no meio do movimento
    assert await h.E(VE) == [True, 'false', False, False] and await h.E("exModel().rows.length") == 5
    await h.pg.click('#exfs'); await h.espera(500); assert await h.E(VE) == [True, 'true', True, True]


async def t_sem_filtro_fica_como_antes(h):
    await abre(h, "{}")
    assert await h.E(VE)  == [False, 'false', False, False] and await h.E("exModel().F||0") == 0
    await h.E("exClose();BF={q:'zzz'};render();exOpen();0"); assert (await h.E(VE))[0] is False, 'busca sem resultado não pode ligar a alavanca'


async def t_movimento_termina_no_lugar(h):
    await abre(h, "{q:'tesco'}")
    r = await h.E("""(async function(){var o=[],h=function(){return Q('exw').querySelector('.sheet').offsetHeight};for(var k=0;k<2;k++){var a=h();Q('exfs').click();
      var A=Q('exw').getAnimations({subtree:true}).filter(function(x){return x.effect.getTiming().duration===260});A.forEach(function(x){x.pause();x.currentTime=0});var i=h();A.forEach(function(x){x.currentTime=259.9});var f=h();
      A.forEach(function(x){x.finish()});await new Promise(function(z){setTimeout(z,150)});o.push(Math.abs(a-i)<3,Math.abs(f-h())<3)}return o})()""")
    assert r == [True] * 4, 'a folha dá um pulo: %s' % r


async def t_documentos_mostram_os_filtros(h):
    await abre(h, "{q:'tesco',a:20}")
    t = await h.E("(async function(){var m=exModel();await xLoadLora();return xLayout(m,xRows(m),'0000-0000','Caio',new Date()).pages.join('')})()")
    assert 'EXTRATO FILTRADO' in t and 'Tesco' in t and 'ACUMULADO' in t and 'Extrato parcial' in t
    for fm, l in (('xlsx', 2), ('lista', 0)):
        assert 'Extrato parcial · Filtros: “tesco”' in await h.E("(EX.fm='%s',exTabs(exModel())[0].r[%d][0].v)" % (fm, l))
    await h.E("exFlt(false);0"); assert (await h.E("exTabs(exModel())[0].r[0].length")) > 3, 'a lista comum não pode ganhar a linha de filtros'
