"""Correções da 0.2.153, confirmadas no celular: o "+" aparece no tutorial mesmo com o Resumo rolado até o fim,
o Voltar do tutorial não trava no passo da moeda (cartão de lançamento fechado), o balão do tutorial não encolhe
nem se solta quando a tela por baixo é redesenhada, e o questionário de impostos segue a ordem certa."""

BASE = ("nome='Caio';PF.nac='IE';PF.nasc='1990-05-10';PF.prd='fixa';PF.pmo='alug';pfSave();var Y=new Date().getFullYear();"
        "for(var i=0;i<25;i++)entries.push({id:900+i,t:'s',val:10+i,cat:'Custos Fixos',sub:'Saúde',desc:'Teste '+i,y:Y,m:new Date().getMonth()+1,day:1});"
        "saveSoon();tab='resumo';render()")


async def t_mais_visivel_no_tutorial(h):
    """Com o Resumo rolado até o fim (o "+" some), o tutorial de Transações volta ao topo e mostra o "+"."""
    await h.pronto(BASE)
    await h.E("tabGo('resumo')();Q('main').scrollTop=99999;fabFade()")
    await h.espera(300)
    await h.E("tourStart(2,{n:'Caio',s:''})")
    await h.espera(1500)
    r = await h.E("[TS[TI].k,getComputedStyle(Q('fab')).visibility,+getComputedStyle(Q('fab')).opacity]")
    assert r[0] == 'fab2', 'o primeiro passo mudou: %s' % r[0]
    assert r[1] == 'visible' and r[2] > .9, 'o "+" ficou invisível no tutorial: %s' % r


async def t_voltar_nao_trava(h):
    """Voltar até o passo da moeda reabre o cartão de lançamento e o destaque cai na linha do valor."""
    await h.pronto(BASE)
    await h.E("tourStart(2,{n:'Caio',s:''})")
    await h.espera(1300)
    i = await h.E("TS.findIndex(function(s){return s.k==='va'})")
    assert i > 0, 'o passo da moeda sumiu do tutorial'
    for _ in range(i + 1):
        await h.E("Q('tour').querySelector('.tok').click()")
        await h.espera(1300)
    await h.E("closeSheet()")
    await h.espera(500)
    await h.E("Q('tour').querySelector('.tbk').click()")
    await h.espera(1500)
    r = await h.E("[TS[TI].k,Q('bg').classList.contains('open'),!!document.querySelector('#bg .vrow'),Q('tour').classList.contains('on'),"
                  "getComputedStyle(Q('tour').querySelector('.tb')).visibility]")
    assert r[0] == 'va', 'o Voltar não chegou ao passo da moeda: %s' % r[0]
    assert r[1] and r[2], 'o cartão de lançamento não reabriu: %s' % r
    assert r[3] and r[4] == 'visible', 'o tutorial travou sem balão: %s' % r


async def t_balao_acompanha_tela_redesenhada(h):
    """No tutorial de Cotações, a lista redesenhada por baixo não deixa o destaque solto nem o balão encolhido."""
    await h.pronto(BASE)
    await h.E("tourStart(4,{n:'Caio',s:''})")
    for _ in range(5):
        await h.espera(1300)
        await h.E("Q('tour').querySelector('.tok').click()")
    await h.espera(1300)
    h0 = await h.E("Q('tour').querySelector('.tb').getBoundingClientRect().height")
    await h.E("var r=Q('cotroot');if(r)r.dataset.s='';cotPaint()")
    await h.espera(700)
    r = await h.E("(function(){var g=Q('tour').querySelector('.trg').getBoundingClientRect(),e=TS[TI].s&&document.querySelector(TS[TI].s);"
                  "if(!e)return null;e=e.getBoundingClientRect();return [TEL.isConnected,Math.abs(g.top-e.top),Q('tour').querySelector('.tb').getBoundingClientRect().height]})()")
    assert r, 'o passo não tem destaque na tela'
    assert r[0], 'o destaque ficou preso no elemento antigo'
    assert r[1] < 12, 'o destaque se soltou do elemento: %s px' % r[1]
    assert r[2] >= h0 - 2, 'o balão encolheu: %s → %s' % (h0, r[2])


async def t_ordem_do_questionario(h):
    """Brasileiro na Irlanda: país → nacionalidade → saída fiscal → prêmio da Irlanda → estado civil."""
    await h.pronto(BASE + ";IR.on=null;IR.nat=undefined;IR.sf=undefined;render()")
    st = "(()=>{var o=Q('qov');if(!o)return '';var k=o.querySelector('.kk,.pfn2');return k?k.textContent:''})()"
    vistos = []
    async def nx():
        await h.E("document.querySelector('#qov [data-iz=next]').click()")
        await h.espera(300)
    await h.E("IQ={nat:'',sf:'',r1:1};irQ1()")
    await h.espera(300)
    vistos.append(await h.E(st))
    await nx(); vistos.append(await h.E(st))
    await h.E("IQ.nat='BR';irQ2()"); await nx(); vistos.append(await h.E(st))
    await h.E("IQ.sf='s';irQ3()"); await nx(); vistos.append(await h.E(st))
    await h.E("document.querySelector('#qov [data-iz=p3]').click()"); await h.espera(300); vistos.append(await h.E(st))
    esperado = ['Onde você vive', 'Nacionalidade', 'Situação fiscal', 'Você sabia?', 'Impostos · Irlanda']
    for v, e in zip(vistos, esperado):
        assert v.startswith(e), 'ordem errada do questionário: %s' % vistos
