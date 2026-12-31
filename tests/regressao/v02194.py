"""Relatórios: diferença em palavras, setas neutras e "vezes" por extenso (dados inventados)."""
from v02192 import abre, VAZA

# x = [categoria ('' é entrada), dezembro, novembro]
def dois(L, f=1):
    return """entries=[];rules=[];%s.forEach(function(x){[11,10].forEach(function(m,i){if(x[i+1])entries.push({id:nid++,t:x[0]?'s':'e',cat:x[0],sub:'',desc:'x',val:x[i+1]*%s,y:2026,m:m,day:5})})});render();if(Q('rlpg'))Q('rlpg').remove();rlOpen();0""" % (L, f)
LE = """(function(){var t=function(e){return e.textContent.replace(/\\s+/g,' ')},g=function(q){return [].map.call(document.querySelectorAll('#rlpg '+q),t)};return {e:g('.rl-e em'),c:g('.rl-c em'),f:g('.rl-f')[0],cor:document.querySelectorAll('#rlpg em .up,#rlpg em .dn,#rlpg em.up,#rlpg em.dn').length}})()"""

async def t_mais_e_menos_em_palavras(h):
    await abre(h)
    await h.E(dois("[['',2000,1000],['Custos Fixos',500,2000],['Conforto',150,100]]"))
    r = await h.E(LE)
    assert r['e'] == ['↑ 100% nov € 1.000,00', '↓ 69% nov € 2.100,00'], r
    assert r['c'] == ['€ 1.500,00 a menos', '€ 50,00 a mais'] and r['cor'] == 0, r

async def t_sem_nada_antes(h):
    await abre(h)
    await h.E(dois("[['',2000,0],['Conforto',150,100]]"))
    r = await h.E(LE)
    assert r['e'][0] == 'nada em nov', r

async def t_aumento_grande_em_vezes(h):
    await abre(h)
    await h.E(dois("[['Conforto',4200,100]]"))
    r = await h.E(LE)
    assert r['e'][1] == '↑ 42 vezes nov € 100,00' and '42 vezes mais em Conforto' in r['f'] and '×' not in r['f'], r

async def t_trilhoes_em_tela_estreita(h):
    await h.pg.set_viewport_size(dict(width=320, height=780))
    await abre(h)
    for f in (1, 1e6, 5e10):
        await h.E("setFs('1.36');" + dois("[['',9307.53,1],['Custos Fixos',1846.21,6468.01],['Liberdade Financeira',1,3500.11],['Conforto',456.14,0]]", f))
        r = await h.E("rlDraw(),%s" % VAZA)
        assert r == [], (f, r)
