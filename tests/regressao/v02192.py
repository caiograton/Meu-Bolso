"""Relatórios, a frase do Resumo e o aviso de saldo negativo (dados inventados)."""
from v02171 import DADOS

# hoje vira 20/12/2026; dois anos de lançamentos simples
HOJE = "(function(d){var D=Date,n=new D(d).getTime();window.Date=class extends D{constructor(){arguments.length?super(...arguments):super(n)}static now(){return n}}})('2026-12-20T12:00:00');"
LANC = """rules=[];entries=[];(function(){var P=function(y,m,d,t,c,n,v){entries.push({id:nid++,t:t,cat:c,sub:'',desc:n,val:v,y:y,m:m,day:d})};
for(var y=2025;y<2027;y++)for(var m=0;m<12;m++){P(y,m,10,'e','','Salário',2000);P(y,m,3,'s','Custos Fixos','Aluguel',y===2026&&m===11?900:800);P(y,m,14,'s','Prazeres','Jantar',y===2026&&m===11?90:100);P(y,m,28,'s','Metas','Viagem',5000)}})();cur={y:2026,m:11};tab='resumo';render();"""
VAZA = """(function(){var P=Q('rlpg').getBoundingClientRect(),R=[];Q('rlpg').querySelectorAll('.cfb *').forEach(function(e){if(e.children.length||!e.textContent.trim())return;var g=document.createRange();g.selectNodeContents(e);var x=g.getBoundingClientRect();if(x.width&&(x.right>P.right-15||x.left<P.left+15))R.push(e.textContent)});return R})()"""

async def abre(h):
    await h.pronto(DADOS)
    await h.E(HOJE + LANC + "0")

async def t_resumo_tem_a_frase_e_so_um_saldo(h):
    await abre(h)
    r = await h.E("(function(){var m=Q('main'),l=m.querySelector('[data-rlo]');return [m.textContent.indexOf('Saldo total hoje'),l.querySelector('p').textContent,l.nextElementSibling.textContent]})()")
    assert r == [-1, 'Até agora, você gastou 13% mais em Custos Fixos que em novembro.', 'Para onde foi o dinheiro'], r

async def t_mes_em_andamento_compara_os_mesmos_dias(h):
    await abre(h)
    await h.E("document.querySelector('#main [data-rlo]').click();0")
    r = await h.E("(function(){var o=rlD(RL);return [o.a.s,o.b.s,o.k[0],document.querySelector('#rlpg .ixs').textContent]})()")
    assert r == [990, 900, 'Custos Fixos', 'Dezembro ainda não acabou: a conta vai só do dia 1 ao 20, nos dois meses.'], r

async def t_ano_conta_metas_mas_nao_como_maior_gasto(h):
    await abre(h)
    await h.E("rlOpen();RL.q='y';rlDraw();0")
    r = await h.E("(function(){return [rlD(RL).a.s,[].map.call(document.querySelectorAll('#rlpg .rl-r'),function(x){return x.textContent})[1],document.querySelectorAll('#rlpg .rl-b .bc').length]})()")
    assert r[0] == 12 * 800 + 100 + 11 * 100 + 90 + 11 * 5000 and 'Aluguel' in r[1] and '900' in r[1] and r[2] == 12, r

async def t_periodo_compara_com_o_anterior(h):
    await abre(h)
    r = await h.E("(function(){RL={q:'p',f:new Date(2026,8,1),u:new Date(2026,10,30)};var o=rlD(RL),s=o.B.map(function(i){return isoOf(i.date)}).sort();return [s[0],s[s.length-1],o.A.length,o.B.length]})()")
    assert r == ['2026-06-03', '2026-08-28', 12, 12], r

async def t_so_um_mes(h):
    await abre(h)
    await h.E("entries=entries.filter(function(e){return e.y===2026&&e.m===11});render();document.querySelector('#main [data-rlo]').click();0")
    r = await h.E("[document.querySelector('#main [data-rlo] small').textContent,document.querySelector('#rlpg .emb b').textContent]")
    assert r == ['Relatórios', 'Falta um mês para comparar'], r

async def t_valores_absurdos_nao_vazam(h):
    """Até 5 casas em duas colunas; com 6, uma linha em cima da outra; nada passa da borda."""
    await h.pg.set_viewport_size(dict(width=360, height=780))
    await abre(h)
    for f, v in ((1, False), (3, False), (60, True), (5e9, True)):
        for fs in ('1', '1.36'):
            await h.E("window.E0=window.E0||JSON.stringify(entries);entries=JSON.parse(E0);entries.forEach(function(e){e.val*=%s});setFs('%s');rlOpen();0" % (f, fs))
            for q in 'myp':
                await h.E("RL.q='%s';rlDraw();0" % q)
                r = await h.E("[%s,document.querySelector('.rl-e').classList.contains('v')]" % VAZA)
                assert r[0] == [], (f, fs, q, r)
                if fs == '1' and q == 'm':
                    assert r[1] == v, (f, r)
            await h.E("Q('rlpg').remove();0")

async def t_voltar_fecha_a_lista_e_depois_a_pagina(h):
    await abre(h)
    await h.E("rlOpen();0")
    await h.espera(400)
    r = await h.E("(function(){document.querySelector('[data-rls=b]').click();var r=[!!Q('acmp')];goBack();r.push(!!Q('acmp'),!Q('rlpg')._c);goBack();return r.concat(!!Q('rlpg')._c)})()")
    assert r == [True, False, True, True], r

async def t_aviso_de_saldo_negativo_so_no_plus(h):
    await abre(h)
    r = await h.E("""(function(){KC.c=[];AC.m=[];AC.a=[{i:1,n:'Revolut',cu:'EUR',c:'#3E6A7A',d:0,v:679.6,s:'2026-12-20',x:1,k:'',h:[]}];entries=[];var k=ym(2026,11);
 rules=[{id:900,t:'e',desc:'Salário',val:1000,cat:'',sub:'Salário',start:k,day:28,ac:1},{id:901,t:'s',desc:'Aluguel',val:1900,cat:'Custos Fixos',sub:'Aluguel',start:k,day:3,ac:1}];
 var f=function(){return avCands().filter(function(x){return x.ty==='pvn'})};isPlus=function(){return true};var a=f(),n=a.length;isPlus=function(){return false};var g=f().length;isPlus=function(){return true};avAct(a[0]);return [n,a[0].t,a[0].x.replace(/\\s/g,' '),g,tab,cur.m]})()""")
    assert r == [1, 'Revolut pode ficar negativo em fevereiro', 'Pelo que já está cadastrado, faltariam € 120,40 no fim do mês.', 0, 'cot', 1], r

async def t_ano_sem_outro_mostra_o_acumulado(h):
    await abre(h)
    r = await h.E("""(function(){entries=entries.filter(function(e){return e.y===2026&&e.m>2});rlOpen();RL.q='y';rlDraw();var P=Q('rlpg');
 var a=[P.querySelectorAll('[data-rls]').length,P.querySelector('.rl-f').textContent,P.querySelector('.ixs').textContent,P.querySelectorAll('.rl-u').length];
 return a})()""")
    assert r == [1, 'Até agora, o que mais pesou foi Metas.', 'Acumulado de abril a dezembro.', 3], r

PREV = """KC.c=[];AC.m=[];AC.a=[{i:1,n:'Revolut',cu:'EUR',c:'#3E6A7A',d:0,v:%s,s:'2026-12-20',x:1,k:'',h:[]}];entries=[];isPlus=function(){return true};
 rules=[{id:900,t:'e',desc:'Salário',val:1000,cat:'',sub:'Salário',start:ym(2026,11),day:28,ac:1},{id:901,t:'s',desc:'Aluguel',val:%s,cat:'Custos Fixos',sub:'Aluguel',start:ym(2026,11),day:%s,ac:1}];render();0"""

async def t_saldo_previsto_e_o_fim_do_mes(h):
    await abre(h)
    await h.E(PREV % ('679.6', '1900', '3'))
    r = await h.E("""(function(){acGo(1);cur={y:2027,m:1};render();var a=[document.querySelector('.ac-d b.g').textContent,document.querySelector('.ac-d p').textContent];document.querySelector('.ac-d b.g').click();
 return a.concat([].map.call(document.querySelectorAll('#acov .kc-tot b'),function(x){return x.textContent})).map(function(x){return x.replace(/\\s/g,' ')})})()""")
    assert r == ['−€ 120,40', 'Começa o mês com € 779,60', '€ 779,60', '+€ 1.000,00', '−€ 1.900,00', '−€ 120,40'], r

async def t_aviso_do_mes_atual_abre_a_conta(h):
    await abre(h)
    await h.E(PREV % ('200', '1320.4', '24'))
    r = await h.E("""(function(){var a=avCands().filter(function(x){return x.ty==='pvn'})[0];avAct(a);return [a.t,cur.m,Q('acov').querySelector('.ac-pl').textContent.replace(/\\s/g,' ')]})()""")
    assert r[0] == 'Revolut pode ficar negativo em dezembro' and r[1] == 0 and 'Janeiro começa com−€ 120,40' in r[2], r

async def t_lista_previsto_nao_sobrepoe(h):
    await h.pg.set_viewport_size(dict(width=360, height=780))
    await abre(h)
    for v in ('1900', '1e9', '1.5e14'):
        await h.E("setFs('1');0")
        await h.E(PREV % ('200', v, '3'))
        for fs in ('1', '1.36'):
            r = await h.E("""(function(){setFs('%s');acGo(1);cur={y:2027,m:1};render();var R=[];document.querySelectorAll('#main .item.pv').forEach(function(i){var b=function(e){var g=document.createRange();g.selectNodeContents(e);return g.getBoundingClientRect()},v=b(i.querySelector('.val')),d=i.querySelector('.desc').getBoundingClientRect();
 if(v.right>innerWidth-15||v.left<15||v.left<d.right&&v.top<d.bottom-3)R.push(i.textContent)});return R})()""" % fs)
            assert r == [], (v, fs, r)

async def t_conta_da_previsao_nao_vaza(h):
    await h.pg.set_viewport_size(dict(width=360, height=780))
    await abre(h)
    await h.E(PREV % ('200', '1.5e14', '24'))
    for fs in ('1', '1.36'):
        r = await h.E("""(function(){setFs('%s');acGo(1);cur={y:2027,m:0};render();pvHow(acOf(1));var R=[];document.querySelectorAll('#acov .kc-tot').forEach(function(e){var g=document.createRange();g.selectNodeContents(e.lastChild);var q=g.getBoundingClientRect(),a=e.getBoundingClientRect();if(q.right>a.right+1||q.left<a.left)R.push(e.textContent)});Q('acov').remove();return R})()""" % fs)
        assert r == [], (fs, r)
