"""Busca e filtros em Transações (0.2.174): lista única de todos os meses, busca, cartão Filtros e calendário de intervalo."""

BASE = ("moeda='EUR';entries.length=0;rules.length=0;(function(){var n=new Date(),id=1,P=function(b){var d=new Date(n.getFullYear(),n.getMonth()-b,1);return{y:d.getFullYear(),m:d.getMonth()}},"
        "a=function(b,k,t,v,c,s,d,x){entries.push(Object.assign({id:id++,t:t,val:v,cat:c,sub:s,desc:d,day:k},P(b),x||{}))};"
        "a(0,1,'s',64.2,'Custos Fixos','Mercado','Tesco');a(1,5,'s',1300,'Custos Fixos','Aluguel','');a(1,15,'e',2850,'','Salário','Firma');a(2,9,'s',18.9,'Custos Fixos','Saúde','Farmácia Boots');"
        "a(3,12,'s',170,'Prazeres','Passeios','Cinema',{cc:'BRL',rate:0.164})})();tab='resumo';render();document.querySelector('nav [data-t=lanc]').click();0")
IDS = "[].map.call(document.querySelectorAll('#main .bf-r .item'),function(x){return x.dataset.edit}).join()"
BAL = "(document.querySelector('.bf-bal')||{}).textContent||''"


async def escreve(h, t):
    await h.pg.fill('.bf-q', t); await h.espera(60); return await h.E(IDS)


async def t_lista_unica_com_todos_os_meses(h):
    await h.pronto(BASE)
    assert await h.E(IDS) == '1,3,2,4,5' and await h.E("document.querySelectorAll('.bf-m').length") == 4
    s = await h.E("Q('saldo').textContent")
    await h.E("shift(-1);0"); assert await h.E("Q('saldo').textContent") == s, 'o saldo do topo deixou de ser o do mês atual'


async def t_busca_por_nome_categoria_e_valor(h):
    await h.pronto(BASE)
    for t, ids in (('FARMACIA', '4'), ('salario', '3'), ('custos fix', '1,2,4'), ('1300', '2'), ('1.300', '2'), ('64,2', '1'), ('64.2', '1'), ('zzz', '')):
        assert await escreve(h, t) == ids, t
    assert 'Nenhum resultado' in await h.E("document.querySelector('.bf-r').textContent")
    await escreve(h, 'farmacia')
    assert await h.E("document.querySelector('.bf-r mark').textContent") == 'Farmácia' and await h.E("document.querySelectorAll('.bf-r .del').length") == 0
    await h.E("render();0"); assert await h.E("document.activeElement.className") == 'bf-q', 'o campo perdeu o foco'
    assert await h.E("goBack()") is True and await h.E(IDS) == '1,3,2,4,5' and await h.E("tab") == 'lanc'
    await escreve(h, '<img src=x onerror=1>'); assert await h.E("document.querySelectorAll('.bf-r img').length") == 0


async def t_filtros_combinam_e_limpar(h):
    await h.pronto(BASE)
    async def f(js):
        return await h.E("(function(){BF=Object.assign({q:''}," + js + ");render();return " + IDS + "})()")
    for js, ids in (("{t:'e'}", '3'), ("{p:'m'}", '1'), ("{c:'Custos Fixos'}", '1,2,4'), ("{c:'Custos Fixos',s:'Saúde'}", '4'), ("{c:'@e'}", '3'), ("{a:60}", '1,3,2'), ("{b:30}", '4,5'), ("{a:80,b:20}", '1,5'), ("{m:'BRL'}", '5'), ("{r:'f'}", ''), ("{t:'s',c:'Custos Fixos',a:50}", '1,2')):
        r = await f(js); assert r == ids, js + ' ' + r
    await h.pg.click('#main [data-bf=clr]'); assert await h.E(IDS) == '1,3,2,4,5'


async def t_cartao_de_filtros_e_baloes(h):
    await h.pronto(BASE)
    await h.pg.click('[data-bf=open]')
    await h.pg.click('#bsf [data-v=s][data-b=l]'); assert 'Escolha uma categoria' in await h.E(BAL)
    await h.pg.click('#bsf [data-v=c][data-b=l]'); await h.pg.click('#bsf [data-b=c][data-v=Conforto]')
    assert 'não tem lançamentos nesta categoria' in await h.E(BAL)
    await h.pg.click('#bsf [data-b=c][data-v="Custos Fixos"]'); await h.pg.click('#bsf [data-v=s][data-b=l]')
    assert await h.E("[].map.call(document.querySelectorAll('#bsf .orow'),x=>x.dataset.v).join()") == ',Aluguel,Mercado,Saúde'
    await h.pg.click('#bsf [data-b=s][data-v=Mercado]'); assert await h.E("document.querySelector('#bsf [data-b=go]').textContent") == 'Ver 1 lançamento'
    await h.pg.click('#bsf [data-gmx]'); assert await h.E(IDS) == '1,3,2,4,5', 'fechar no × aplicou os filtros'
    await h.pg.click('[data-bf=open]'); await h.pg.click('#bsf [data-b=t][data-v=e]'); await h.pg.click('#bsf [data-b=go]')
    assert await h.E(IDS) == '3' and await h.E("document.querySelector('.bf-i em').textContent") == '1'


async def t_calendario_de_intervalo(h):
    await h.pronto(BASE)
    await h.pg.click('[data-bf=open]'); await h.pg.click('#bsf [data-b=cal]'); await h.pg.click('#bsc [data-c="-1"]')
    assert await h.E("document.querySelector('#bsc .save').disabled") is True
    await h.pg.click('#bsc [data-d$="-20"]'); await h.pg.click('#bsc [data-d$="-10"]')   # ao contrário: o app põe na ordem
    await h.pg.click('#bsc .save'); await h.pg.click('#bsf [data-b=go]'); assert await h.E(IDS) == '3'


async def t_fixo_futuro_so_com_datas(h):
    await h.pronto(BASE + ";(function(){var n=new Date();rules.push({id:77,t:'s',val:10,cat:'Prazeres',sub:'Streaming',desc:'',day:1,start:ym(n.getFullYear(),n.getMonth()),per:1});render()})();0")
    n = await h.E("document.querySelectorAll('#main .bf-r .item[data-edit^=r77]').length"); assert n == 1, n
    q = "(function(){var n=new Date();BF={q:'',r:'f',p:'c',f:isoOf(n),u:isoOf(new Date(n.getFullYear(),n.getMonth()+3,0))};render();return document.querySelectorAll('#main .bf-r .item').length})()"
    assert await h.E(q) in (2, 3)


async def t_entradas_do_resumo_e_saiba_mais(h):
    await h.pronto(BASE)
    await h.pg.click('nav [data-t=resumo]'); await h.E("var c=new Date();while(cur.y*12+cur.m>c.getFullYear()*12+c.getMonth()-1)shift(-1);0"); await h.pg.click('#main [data-lf=e]')
    assert await h.E(IDS) == '3' and await h.E("document.querySelector('.bf-i em').textContent") == '2'
    await h.pg.click('[data-bf=open]'); await h.pg.click('#bsf [data-hk=bfp]'); await h.pg.click('#bsf .hilnk'); await h.espera(300)
    assert await h.E("HPC.id+HPC.open") == 'bf3' and await h.E("!!Q('bsf')")


async def t_muitos_lancamentos_carregam_aos_poucos(h):
    await h.pronto("entries.length=0;for(var i=0;i<4000;i++)entries.push({id:i+1,t:'s',val:i%90+1,cat:'Prazeres',sub:'Passeios',desc:'Item '+i,y:2020+i%5,m:i%12,day:i%28+1});tab='lanc';FXV='lanc';render();0")
    assert await h.E("document.querySelectorAll('.bf-r .item').length") == 60
    await h.E("Q('main').scrollTop=1e6;0"); await h.espera(200)
    assert await h.E("document.querySelectorAll('.bf-r .item').length") > 60
    assert await h.E("(function(){var t=performance.now();BF.q='item 39';bfUp();return performance.now()-t})()") < 600


async def t_nada_passa_entre_a_onda_e_o_mes(h):
    """Ao rolar, nenhum lançamento aparece no vão entre a onda do cabeçalho e o nome do mês preso no topo."""
    await h.pronto(BASE + ";(function(){for(var i=0;i<60;i++)entries.push({id:500+i,t:'s',val:5,cat:'Prazeres',sub:'Passeios',desc:'x',y:2025,m:i%12,day:i%28+1});render()})();0")
    q = ("(function(){var M=Q('main'),r=document.querySelector('.bf-r'),b=[];for(var y=0;y<2600;y+=7){M.scrollTop=y;var t=M.getBoundingClientRect().top;if(r.getBoundingClientRect().top>t+48)continue;"
         "for(var x=20;x<400;x+=40)for(var k=2;k<50;k+=6){var e=document.elementsFromPoint(x,t+k)[0],n=0;if(e.id==='soft'||e.closest('header'))continue;if(e.closest('.item'))b.push([y,x,k])}}return b.length})()")
    assert await h.E(q) == 0
