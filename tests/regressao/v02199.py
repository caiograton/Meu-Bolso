"""As áreas do app sempre com os mesmos números: cada mudança é comparada em todas elas (dados inventados)."""
from v02171 import DADOS

LANC = """(function(){rules=[];entries=[];var n=new Date();AC.a=[];window.M0=ym(n.getFullYear(),n.getMonth());
for(var k=0;k<6;k++){var K=kYM(M0-k);[['Custos Fixos','Mercado',100],['Conforto','Roupas',200.55],['Prazeres','',33.33],['','',7.77]].forEach(function(x){entries.push({id:nid++,t:'s',cat:x[0],sub:x[1],desc:'L'+k+x[0],val:x[2],goal:'',rate:1,y:K.y,m:K.m,day:1})});
entries.push({id:nid++,t:'e',cat:'',sub:'Salário',desc:'S'+k,val:3000,goal:'',rate:1,y:K.y,m:K.m,day:1})}cur=kYM(M0);render()})();0"""

# o que cada área mostra, lido da tela, contra a soma feita direto na lista guardada
CONFERE = """(function(){var E=[],n=function(t){return t.replace(/[^0-9]/g,'')},f=function(v){return n(nf.format(v))},ver=function(a,t,v){if(n(t)!==f(v))E.push(a+': '+t+' x '+nf.format(v))};
document.querySelector('nav [data-t=resumo]').click();var c0=cur;
for(var k=0;k<4;k++){cur=kYM(M0-k);render();var m=Q('main'),e=0,s=0,c={};entries.concat(rules.filter(function(r){return r.start<=M0-k}).map(function(r){return Object.assign({},r,{y:cur.y,m:cur.m})})).forEach(function(x){if(x.y!==cur.y||x.m!==cur.m)return;if(x.t==='e')e+=x.val;else{s+=x.val;c[x.cat]=(c[x.cat]||0)+x.val}});
ver('Saldo',Q('saldo').textContent,Math.abs(e-s));ver('Entradas',m.querySelector('.row2 .in b').textContent,e);ver('Saídas',m.querySelector('.row2 .out b').textContent,s);
if(Math.abs(BARS[5].t.e-e)+Math.abs(BARS[5].t.s-s)>.01)E.push('Gráfico '+k);
var o=0;m.querySelectorAll('.bsr').forEach(function(x){var t=x.querySelector('.bsf span')||x.querySelector('.bsq'),v=t.firstChild.textContent;o+=+n(v)/100});if(Math.abs(o-s)>.02)E.push('Orçamento '+o+' x '+s);
var p=0;m.querySelectorAll('.donut .lgc em').forEach(function(x){p+=parseInt(x.textContent)});if(p!==100)E.push('Rosca soma '+p+'%');
bfHtml();if(Math.abs((BFX.S[M0-k]||0)-(e-s))>.01)E.push('Transações '+k)}cur=c0;render();return E})()"""
MES = "ym(cur.y,cur.m)-M0"
SALVA = "(function(id,v){openSheet(id);Q('fv').value=v;Q('fv').dispatchEvent(new Event('input',{bubbles:true}));Q('save').click()})"


async def t_todas_as_areas_com_os_mesmos_numeros(h):
    await h.pronto(DADOS); await h.E(LANC)
    async def ok(q):
        await h.espera(350); r = await h.E(CONFERE); assert r == [], '%s: %s' % (q, r)
    await ok('início')
    await h.E(SALVA + "(entries.find(function(e){return e.desc==='L1Conforto'}).id,'700,00');0"); await ok('editar mês passado')
    await h.E("undDel({[entries.find(function(e){return e.desc==='L2Prazeres'}).id]:1},0);0"); await ok('apagar')
    await h.E("undDo(UND[UND.length-1].id);0"); await ok('desfazer')
    await h.E("rules.push({id:nid++,t:'s',cat:'Custos Fixos',sub:'Aluguel',desc:'Aluguel',val:900,goal:'',rate:1,day:1,start:M0-2});render();0"); await ok('fixo')
    await h.E(SALVA + "('r'+rules[0].id,'950,00');0"); await ok('editar fixo')


async def t_salvar_nao_troca_o_mes_do_resumo(h):
    await h.pronto(DADOS); await h.E(LANC)
    await h.E(SALVA + "(entries.find(function(e){return e.desc==='L2Conforto'}).id,'700,00');0"); await h.espera(400)
    assert await h.E(MES) == 0, 'o Resumo pulou de mês'
    await h.E("shift(-3);0"); await h.E(SALVA + "(entries.find(function(e){return e.desc==='L1Conforto'}).id,'800,00');0"); await h.espera(400)
    assert await h.E(MES) == -3, 'o Resumo saiu do mês que a pessoa via'


async def t_mes_novo_ao_voltar_para_o_app(h):
    await h.pronto(DADOS); await h.E(LANC)
    vira = "(function(){var D=Date,b=new D(),n=new D(b.getFullYear(),b.getMonth()+1,2,10).getTime();window.Date=class extends D{constructor(){arguments.length?super(...arguments):super(n)}static now(){return n}};document.dispatchEvent(new Event('visibilitychange'))})();"
    await h.E(vira + "0")
    assert await h.E(MES) == 1, 'o Resumo ficou no mês que passou'


async def t_por_banco_nos_relatorios(h):
    await h.pronto(DADOS); await h.E(LANC)
    await h.E("rlOpen();0"); await h.espera(300)
    assert await h.E("!document.querySelector('#rlpg .rl-bk')"), 'sem banco cadastrado não aparece'
    r = await h.E("pc100([1,1,1]).concat(pc100([5]),pc100([999,1]))")
    assert r == [34, 33, 33, 100, 100, 0], r
