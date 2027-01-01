"""Conferir com € 0,00, banco sempre no mês atual e puxar sem itens soltos (0.2.185)."""
from v02177 import abre

BANCO = ("isPlus=function(){return true};AC.a=[{i:1,n:'Wise',cu:'EUR',c:'#2BB34A',d:0,v:500,s:exIso(new Date(new Date().getFullYear(),new Date().getMonth()-3,1)),x:1,k:'',h:[]}];AC.n=2;AC.s={};AC.m=[];rules=[];entries=[];"
         "KC.c=[{id:1,bk:'Wise',nk:'',br:'v',fin:'8688',lim:3000,fc:28,vc:5,col:'#2BB34A',pm:'c',x:0,at:1,ac:1}];KC.b=[];KC.p={};KC.n=50;0")
MES = "(function(){var t=new Date();return cur.y===t.getFullYear()&&cur.m===t.getMonth()})()"


async def t_conferir_aceita_zero(h):
    await abre(h); await h.E(BANCO); await h.E("acGo(1);document.querySelector('.ac-d .ac-ck').click();document.querySelector('#acov [data-z=n]').click();0")
    await h.pg.locator('#acov .ac-s input').press_sequentially('0')
    assert await h.E("document.querySelector('#acov .ac-s input').value") == '0,00', 'o campo apagou o zero'
    await h.E("document.querySelector('#acov [data-z=a]').click();0")
    assert await h.E("[acAll()[1].b,acOk(AC.a[0])]") == [0, True]


async def t_banco_abre_no_mes_atual(h):
    await abre(h); await h.E(BANCO)
    for fecha in ("document.querySelector('[data-kcb]').click()", "goBack()"):
        await h.E("acGo(1);shift(6);0"); assert not await h.E(MES)
        await h.E(fecha + ";0"); assert await h.E(MES), 'fechar o banco deve voltar ao mês atual'
    await h.E("shift(6);document.querySelector('[data-aca]').click();0"); assert await h.E(MES), 'o banco deve abrir no mês atual'


async def t_puxar_e_voltar_leva_tudo_junto(h):
    """Puxar além do fim e voltar com o dedo: nenhum filho da tela pode atrasar em relação aos outros."""
    await h.pg.clock.set_system_time("2026-12-30T12:00:00")  # a fatura fecha dia 28: a linha da anterior só aparece depois
    await abre(h); await h.E(BANCO); await h.E("acGo(1);Q('main').scrollTop=9999;0"); await h.espera(300)
    assert await h.E("!!document.querySelector('#main .kc-ant')")
    await h.E("window.EL=[].filter.call(Q('main').children,function(e){return e.getClientRects().length});window.B0=EL.map(function(e){return e.getBoundingClientRect().top});window.MX=0;window.PX=0;window.RUN=1;"
              "(function f(){if(!RUN)return;var d=EL.map(function(e,i){return e.getBoundingClientRect().top-B0[i]});MX=Math.max(MX,Math.max.apply(0,d)-Math.min.apply(0,d));PX=Math.max(PX,-Math.min.apply(0,d));requestAnimationFrame(f)})();0")
    toque = lambda t, y=0: h.cdp.send('Input.dispatchTouchEvent', {'type': t, 'touchPoints': [{'x': 200, 'y': y}] if t != 'touchEnd' else []})
    await toque('touchStart', 600)
    for y in [600 - 13 * i for i in range(1, 11)] + [470 + 13 * i for i in range(1, 15)]:
        await toque('touchMove', y); await h.espera(16)
    await toque('touchEnd')
    await h.espera(450); await h.E("RUN=0;0")
    assert await h.E("PX") > 10, 'a tela não esticou'
    assert await h.E("MX") < 1, 'itens soltos: %s px' % await h.E("MX")
    assert await h.E("(function(){var e=document.querySelector('.kc-ant'),r=[];[].forEach.call(document.styleSheets,function(s){try{[].forEach.call(s.cssRules,function(c){if(c.selectorText==='.kc-ant:active, .ac-r:active, .ac-h:active')r.push(c.style.transform)})}catch(x){}});return r[0]})()") == 'none', 'a linha não pode encolher ao toque'
