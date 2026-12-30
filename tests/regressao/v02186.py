"""Conflitos: extrato e fatura importados, desfazer e gerar o extrato do app."""
from v02171 import gera, DADOS

async def t_importar_desfazer_e_gerar(h):
    await h.pronto(DADOS + "isPlus=function(){return true};IMPS=[];rules=[];KC.c=[];KC.b=[];KC.p={};AC.m=[];AC.s={};AC.a=[{i:1,n:'AIB',cu:'EUR',c:'#7B4B94',d:0,v:340,s:'2026-08-01',x:1,k:'',h:[]}];AC.n=2;entries=[{id:nid++,t:'s',cat:'Prazeres',sub:'Restaurante',desc:'Set',val:9,cc:null,rate:null,y:2026,m:8,day:3,ac:1}];ACP=null;moeda='EUR';window.DV=[];exDeliver=async function(f){DV.push(f[0].name.split('-')[0]+':'+f[0].size)};0")
    b0 = await h.E("acAll()[1].b")
    t = 'Date,Description,Amount,Balance\n2026-10-02,Salary,1000,1000\n2026-11-10,Tesco,-200,800\n2026-12-15,Gym,-100,700\n'
    await h.E("imPick(new File([%r],'aib.csv'))" % t); await h.espera(500); await h.E("imConfirm()"); await h.espera(600)
    await h.E("document.querySelector('#acov .save').click();0"); await h.espera(200)
    await h.E("Q('acov')&&document.querySelector('#acov [data-z=k]').click();['imdone','imq'].forEach(function(x){imShow(x,false)});0")
    assert await h.E("[entries.length,acAll()[1].b]") == [4, b0 + 700]
    for f in ('pdf', 'xlsx', 'lista'):
        await gera(h, f); await h.E("Q('exview').click();0"); await h.espera(300); assert await h.E("!Q('exv').hidden"), f
        x = await h.E("Q('exv').innerText"); await h.E("Q('exv').hidden=true;exClose();0")
    await h.E("IM_U=IMPS[0].id;imUndo(false);0"); await h.espera(200)
    assert await h.E("[entries.length,entries[0].desc,acAll()[1].b,IMPS.length]") == [1, 'Set', b0, 0], 'desfazer devolve tudo como estava'

async def t_arrastar_volta_do_banco(h):
    """Dentro do banco, da esquerda para a direita volta à lista; durante o gesto a tela mantém o mesmo visual."""
    await h.pronto(DADOS + "KC.c=[];KC.b=[];KC.p={};AC.m=[];AC.s={};AC.a=[{i:1,n:'AIB',cu:'EUR',c:'#7B4B94',d:0,v:340,s:'2026-08-01',x:1,k:'',h:[]}];AC.n=2;tab='cot';render();acGo(1);Q('main').scrollTop=0;0")
    v = "(function(s){return [].map.call(document.querySelectorAll(s+' .kc-h,'+s+' .ac-d'),function(e){var c=getComputedStyle(e);return [c.color,c.fontSize,c.textTransform,c.width].join()}).join('|')})"
    a = await h.E(v + "('#main')")
    await h.arrasta(60, 640, 200, 640, 12, soltar=False)
    assert a and await h.E(v + "('.swc')") == a, 'o visual muda durante o gesto'
    await h.solta(); await h.espera(600)
    await h.E("acGo(1);0"); await h.arrasta(60, 640, 340, 640, 14); await h.espera(600)
    assert await h.E("[tab,!!document.querySelector('#main .ac-d'),!!document.querySelector('#main .ac-t')]") == ['cot', False, True]

async def t_extrato_velho_nao_mexe_no_saldo_digitado(h):
    await h.pronto(DADOS + "isPlus=function(){return true};IMPS=[];rules=[];entries=[];KC.c=[];KC.b=[];KC.p={};AC.m=[];AC.s={};AC.a=[{i:1,n:'AIB',cu:'EUR',c:'#7B4B94',d:0,v:340,s:exIso(new Date()),x:Date.now(),k:'',h:[]}];AC.n=2;moeda='EUR';0")
    d = await h.E("(function(){var d=new Date();d.setDate(d.getDate()-20);return exIso(d)})()")
    await h.E("imPick(new File([%r],'aib.csv'))" % ('Date,Description,Amount,Balance\n%s,Salary,1000,1000\n%s,Tesco,-200,800\n' % (d, d))); await h.espera(500)
    await h.E("imConfirm()"); await h.espera(600); await h.E("document.querySelector('#acov .save').click();0"); await h.espera(300)
    assert await h.E("[entries.length,acAll()[1].b]") == [2, 340]
