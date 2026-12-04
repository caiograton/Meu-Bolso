"""Correções da 0.2.92, confirmadas no celular."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rodar import CARTAO  # noqa

COMPRA = CARTAO + ("KC.b=[{id:2,c:1,d:'Geladeira',cat:'Custos Fixos',sub:'Casa',v:643.34,n:10,y:2026,m:6,day:3,seen:1,"
                   "oc:'BRL',ov:3899,rt:0.165,rd:'2026-07-03',obs:'Loja do centro'}];tab='lanc';FXV='lanc';cur={y:2026,m:11};render()")
LINHA = '#main .item[data-edit^="k2"]'


async def t_balao_da_observacao_fecha(h):
    """O balão da observação (moedinha) fecha ao trocar de aba, ao tocar fora e no voltar."""
    await h.pronto(COMPRA)
    aberto = "!Q('obt').hidden"
    await h.toca(LINHA + ' .obc'); await h.espera(300)
    assert await h.E(aberto), 'o balão não abriu'
    await h.pg.click('nav [data-t=resumo]'); await h.espera(400)
    assert not await h.E(aberto), 'trocar de aba não fechou o balão'
    await h.pg.click('nav [data-t=lanc]'); await h.espera(400)
    await h.toca(LINHA + ' .obc'); await h.espera(300)
    await h.pg.touchscreen.tap(380, 640); await h.espera(300)
    assert not await h.E(aberto), 'tocar fora não fechou o balão'
    await h.toca(LINHA + ' .obc'); await h.espera(300)
    assert await h.E(aberto), 'o balão não abriu de novo'
    assert await h.E("goBack()") is True and not await h.E(aberto), 'o voltar não fechou o balão'


async def t_moedinha_so_mostra_a_observacao(h):
    """Na parcela do cartão, a moedinha mostra só a observação: não abre a janela da compra junto."""
    await h.pronto(COMPRA)
    await h.toca(LINHA + ' .obc'); await h.espera(600)
    assert await h.E("!Q('obt').hidden"), 'o balão da observação não abriu'
    assert not await h.E("!!Q('kcbd')"), 'a moedinha abriu a janela da compra'


async def t_guardando_por_mes_com_prazo_embaixo(h):
    """No cartão da meta, "Guardando por mês" fica empilhado: o prazo numa linha embaixo, nunca por cima do título."""
    await h.pronto("tab='metas';render()")
    await h.E("openGoal(null,true)"); await h.espera(700)
    await h.pg.fill('#gn', 'Viagem ao Japão para conhecer Kyoto e Osaka')
    await h.pg.click('#gt'); await h.pg.keyboard.type('600000')
    await h.pg.click('#gs0'); await h.pg.keyboard.type('50000')
    await h.E("Q('gdt').value='30/07/2027';Q('gdt').dispatchEvent(new Event('input',{bubbles:true}));Q('gdt').dispatchEvent(new Event('change',{bubbles:true}));document.activeElement.blur()")
    await h.espera(400)
    assert 'lg' in await h.E("Q('gmcalc').className"), 'o formato empilhado não foi usado'
    r = await h.E("(()=>{var a=Q('gmcalc').querySelector('.gmcv').getBoundingClientRect(),b=Q('gmcalc').querySelector('.gmcr').getBoundingClientRect();return [a.bottom,b.top]})()")
    assert r[1] >= r[0] - 1, 'o prazo ficou por cima do valor/título'


async def t_compra_em_outra_moeda_sobrevive_ao_reabrir(h):
    """Ao reabrir o app, a compra em outra moeda mantém moeda e valor original, cotações e parcelas pagas antes."""
    await h.pronto(COMPRA)
    await h.E("var b=kBuy(2);b.pk={0:0.17};b.pp={1:{d:'2026-12-04',g:'p1',r:0.164}};b.pay=[{id:'p1',d:'2026-12-04',ks:[1],o:389.9,e:63.94,r:0.164,src:'u',q:0}];kSave()")
    await h.espera(1500)
    await h.pg.reload(); await h.espera(1800)
    b = await h.E("JSON.stringify((()=>{var b=kBuy(2);return b&&{oc:b.oc,ov:b.ov,rt:b.rt,rd:b.rd,pk:b.pk,pp:b.pp,pay:b.pay&&b.pay.length}})())")
    import json
    b = json.loads(b)
    assert b and b['oc'] == 'BRL' and b['ov'] == 3899 and b['rt'] == 0.165 and b['rd'] == '2026-07-03', 'perdeu moeda/valor original: %s' % b
    assert b['pk'] == {'0': 0.17} and b['pp']['1']['d'] == '2026-12-04' and b['pay'] == 1, 'perdeu cotações ou pagamentos: %s' % b
