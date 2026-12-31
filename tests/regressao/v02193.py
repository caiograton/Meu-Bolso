"""Aviso de banco que já está negativo e Saldo hoje negativo em vermelho (dados inventados)."""
from v02192 import abre, PREV

# o gasto fixo cai no próprio dia do cadastro: o banco já fica negativo na hora
NEG = PREV % ('500', '9000', '20')
AVS = "avLoad().filter(function(x){return x.ty==='pvn'}).map(function(x){return [x.t,x.x.replace(/\\s/g,' ')]})"

async def t_banco_ja_negativo_avisa(h):
    await abre(h)
    await h.E("ACP=null;" + NEG)
    r = await h.E("(function(){avSync();var s=acAll()[1].b,a=%s;avAct(avCands().filter(function(x){return x.ty==='pvn'})[0]);return [s,a,tab,cur.m,!!Q('acov')]})()" % AVS)
    assert r == [-8500, [['Revolut está negativo', 'Faltam € 8.500,00 para voltar a zero.']], 'cot', 11, False], r

async def t_aviso_some_quando_volta_ao_positivo(h):
    await abre(h)
    await h.E("ACP=null;" + NEG)
    r = await h.E("(function(){avSync();var n=%s.length;entries.push({id:nid++,t:'e',cat:'',sub:'Renda extra',desc:'Venda',val:90000,y:2026,m:11,day:20,ac:1});render();avSync();return [n,%s.length]})()" % (AVS, AVS))
    assert r == [1, 0], r

async def t_banco_negativo_so_no_plus(h):
    await abre(h)
    await h.E("ACP=null;" + NEG)
    r = await h.E("(function(){isPlus=function(){return false};return avCands().filter(function(x){return x.ty==='pvn'}).length})()")
    assert r == 0, r

async def t_saldo_hoje_negativo_em_vermelho(h):
    await abre(h)
    await h.E("ACP=null;" + NEG)
    r = await h.E("(function(){acGo(1);var b=document.querySelector('.ac-d b.g'),a=b.style.color;entries.push({id:nid++,t:'e',cat:'',sub:'',desc:'Venda',val:9000,y:2026,m:11,day:20,ac:1});render();return [a,document.querySelector('.ac-d b.g').style.color]})()")
    assert r == ['var(--exp)', ''], r
