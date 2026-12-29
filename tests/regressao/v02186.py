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
