"""Editar e apagar vários: segurar, mês inteiro, apagar, trocar categoria e desfazer (0.2.177)."""
from v02174 import BASE

LISTA = """entries=[[1,'s','Conforto','Restaurante',20,'A',11,20],[2,'s','Conforto','Restaurante',30,'B',11,18],[3,'e','','Salário',900,'C',11,5],[4,'s','Custos Fixos','Mercado',12,'D',10,9],[5,'s','','',7,'E',10,2]]
 .map(function(x){return{id:x[0],t:x[1],cat:x[2],sub:x[3],val:x[4],desc:x[5],goal:'',cc:null,rate:1,y:2026,m:x[6],day:x[7]}});entries[4].qk=1;entries[1].imp=9;
 rules=[{id:50,t:'s',cat:'Custos Fixos',sub:'Aluguel',val:800,desc:'',goal:'',cc:null,rate:1,day:1,start:ym(2026,10)}];nid=100;KC.b=[];BF={q:''};render();0"""
ESC = "MS&&Object.keys(MS).map(Number)"


async def abre(h):
    await h.pronto(BASE); await h.E(LISTA)


async def segura(h, sel, ms=600):
    b = await h.pg.evaluate("s=>{var e=document.querySelector(s),r;e.scrollIntoView({block:'center'});r=e.getBoundingClientRect();return[r.x+60,r.y+r.height/2]}", sel)
    T = lambda t, p: h.cdp.send('Input.dispatchTouchEvent', dict(type=t, touchPoints=p))
    await T('touchStart', [dict(x=b[0], y=b[1])]); await h.espera(ms); await T('touchEnd', []); await h.espera(120)


async def t_segurar_comeca_e_toque_marca(h):
    await abre(h); await segura(h, '.item[data-edit="1"]', 150); await h.E("closeSheet();0"); assert await h.E(ESC) is None, 'toque curto não pode escolher'
    await segura(h, '.item[data-edit="1"]'); assert await h.E(ESC) == [1], 'soltar o dedo desmarcou'
    await h.espera(700); await h.pg.tap('.item[data-edit="2"]'); assert await h.E(ESC) == [1, 2]
    assert not await h.E("Q('bg').classList.contains('open')"), 'abriu o lançamento no meio da escolha'
    await h.pg.tap('.item[data-edit="r50"]'); assert await h.E(ESC) == [1, 2], 'fixo não pode ser escolhido'
    assert await h.E("goBack()") and await h.E("MS===null&&!Q('msb')"), 'o voltar deve só cancelar'


async def t_mes_inteiro(h):
    await h.pg.clock.install(time='2026-12-20T12:00:00')  # os dados são de 2026
    await abre(h); await segura(h, '.bf-m'); assert await h.E(ESC) == [1, 2, 3]
    await h.E("msDo('del');0"); t = await h.E("document.querySelector('#k94c,.k94c,[id^=k94]').textContent"); assert 'dezembro 2026' in t and '1 fixo' in t, t


async def t_apagar_e_desfazer(h):
    await abre(h); await h.E("entries[3].cp='0123456789abcdef';var A0=JSON.stringify(entries);msSet({1:1,4:1});msDo('del');0"); assert '1 tem comprovante' in await h.E("Q('k94c').textContent"); assert await h.E("entries.length") == 5, 'apagou sem confirmar'
    await h.E("document.querySelector('.dzgo').click();0"); assert await h.E("entries.map(function(e){return e.id})") == [2, 3, 5] and await h.E("rules.length") == 1
    assert '2 lançamentos apagados' in await h.E("document.querySelector('.bf-bal').textContent")
    await h.E("entries.push(Object.assign({},entries[0],{id:101}));document.querySelector('.bf-bal button').click();0")
    assert await h.E("entries.map(function(e){return e.id})") == [1, 2, 3, 4, 5, 101], 'desfazer não pode perder o que entrou depois'
    assert await h.E("JSON.stringify(entries.slice(0,5))===A0")


async def t_trocar_categoria(h):
    await abre(h); await h.E("var A0=JSON.stringify(entries);msSet({1:1,3:1});msDo('ed');document.querySelector('#mse [data-v=cat]').click();0"); assert not await h.E("!!Q('msc')"), 'saída com entrada não troca'
    await h.E("msSet({1:1,2:1,5:1});msDo('ed');document.querySelector('#mse [data-v=cat]').click();0"); await h.pg.tap('#msc [data-mc=go]'); assert await h.E("!!Q('msc')"), 'trocou sem escolher'
    await h.E("document.querySelector('#msc [data-mc=c][data-c=Prazeres]').click();document.querySelector('#msc [data-mc=new]').click();Q('msni').value='Viagem X';document.querySelector('#msc [data-mc=add]').click();document.querySelector('#msc [data-mc=go]').click();0")
    await h.E("document.querySelector('#mse .save').click();0")
    r = await h.E("entries.map(function(e){return[e.cat,e.sub,e.qk||0,e.ied||0]})")
    assert r[0] == ['Prazeres', 'Viagem X', 0, 0] and r[1] == ['Prazeres', 'Viagem X', 0, 1] and r[4][2] == 0 and r[2][1] == 'Salário', r
    await h.E("document.querySelector('.bf-bal button').click();0"); assert await h.E("JSON.stringify(entries)===A0") and await h.E("CATS.Prazeres.indexOf('Viagem X')>=0")


async def t_escolher_todos_so_o_encontrado(h):
    await abre(h); await h.E("BF={q:'restaurante'};render();msSet({});msDo('all');0"); assert await h.E(ESC) == [1, 2]
    await h.E("document.querySelector('nav [data-t=resumo]').click();0"); await h.espera(500); assert await h.E("MS===null&&!Q('msb')"), 'trocar de aba deve sair da escolha'


async def t_milhares_sem_travar(h):
    await abre(h); await h.E("for(var i=0;i<10000;i++)entries.push({id:1000+i,t:'s',cat:'Conforto',sub:'Restaurante',val:5,desc:'',goal:'',cc:null,rate:1,y:2026-i%8,m:i%12,day:i%28+1});render();msSet({});0")
    t = await h.E("(function(){var a=performance.now();msDo('all');for(var i=0;i<5;i++)document.querySelectorAll('.bf-r .item')[i].click();return(performance.now()-a)/6})()"); assert t < 250, 'cada toque levou %d ms' % t


async def t_espaco_antes_do_trecho_dourado(h):
    # confirmado pelo Caio em 28/12/2026: "Estorno Tesco" aparecia como "EstornoTesco"
    await abre(h); await h.E("entries[0].desc='de Simone Graton';BF={q:'simone'};render();0"); await h.espera(200)
    r = await h.E("""(function(){var m=document.querySelector('.bf-r mark'),p=m.previousSibling,g=document.createRange();if(!p||!/ $/.test(p.data))return[m.textContent,'sem espaço no texto'];
      g.setStart(p,0);g.setEnd(p,p.data.trimEnd().length);var s=document.createElement('span');s.textContent='a a';s.style.whiteSpace='pre';m.parentNode.appendChild(s);var w=s.getBoundingClientRect().width;s.textContent='aa';w-=s.getBoundingClientRect().width;s.remove();
      return[m.textContent,m.getBoundingClientRect().left-g.getBoundingClientRect().right,w]})()""")
    assert r[0] == 'Simone' and isinstance(r[1], (int, float)) and r[1] >= r[2] * .8, 'o trecho dourado cobre o espaço: %s' % r
