"""Cartões: fatura paga no banco, pagamento antigo, fechamento, faturas antigas e etiquetas (dados inventados)."""
from v02171 import DADOS

# hoje = 31/12/2026; cartão fecha 7 dias antes do dia 5 e a compra desse dia vai para a próxima; K = ano*12+mês (fev/2025 = 24301)
CARTAO = DADOS + """moeda='BRL';rules=[];entries=[];FATS=[];AC.a=[{i:1,n:'Nubank',cu:'BRL',c:'#820AD1',d:0,v:5000,s:'2026-12-31',x:1,k:'',h:[]}];AC.n=2;AC.s={};AC.m=[];
KC.c=[{id:1,bk:'Nubank',nk:'',br:'m',fin:'5467',lim:10450,fc:28,vc:5,fa:7,cd:1,col:'#820AD1',pm:'c',x:0,at:1,ac:1}];KC.p={};KC.pd={};KC.n=50;
KC.b=[{id:1,c:1,d:'Posto',cat:'Conforto',sub:'',v:100,n:1,y:2025,m:1,day:10,seen:1},{id:2,c:1,d:'Loja',cat:'Conforto',sub:'',v:300,n:3,y:2025,m:1,day:12,seen:1}];isPlus=function(){return true};render();acGo(1,1);0"""


async def abre(h):
    await h.pg.clock.set_system_time('2026-12-31T12:00:00')
    await h.pronto(CARTAO)


async def paga(h, m):
    """toca em "Paguei a fatura" na fatura do mês m de 2025 e confirma o que já vem marcado"""
    await h.E("cur={y:2025,m:%d};render();document.querySelector('[data-kcpay]').click();0" % m)
    await h.E("document.querySelector('#acov .save').click();0")


async def t_fatura_paga_aparece_no_banco(h):
    await abre(h); await paga(h, 1)
    assert await h.E("AC.m.map(function(m){return [m.t,m.f,m.K,m.v,m.d]})") == [['f', 1, 24301, 200, '2025-03-05']]
    await h.E("cur={y:2025,m:2};render();0")
    assert '200,00' in await h.E("Q('main').textContent.split('Saiu em')[1].slice(0,30)"), 'o pagamento não somou em Saiu'
    assert await h.E("lanc(2025,2).filter(function(i){return i.val===200}).length") == 0, 'o pagamento entrou em Transações e contaria duas vezes'


async def t_pagar_fatura_antiga_nao_muda_o_saldo(h):
    await abre(h); await paga(h, 1)
    assert await h.E("acAll()[1].b") == 5000
    await h.E("kcUnpay(1);cur={y:2025,m:1};render();0")
    await h.E("document.querySelector('[data-kcpay]').click();Q('kpgd').value='2027-02-01';document.querySelector('#acov .save').click();0")
    assert await h.E("!!Q('acov')&&!kPaid(KC.c[0],24301)"), 'aceitou pagamento no futuro'


async def t_fechamento_dias_antes_do_vencimento(h):
    await abre(h)
    assert await h.E("[24300,24301,24302].map(function(K){return exIso(kClose(KC.c[0],K))})") == ['2025-01-29', '2025-02-26', '2025-03-29']
    dia = "[25,26,27].map(function(d){return kK0(KC.c[0],{y:2025,m:1,day:d})})"
    assert await h.E(dia) == [24301, 24302, 24302], 'a compra do dia do fechamento vai para a próxima'
    await h.E("KC.c[0].cd=0;0"); assert await h.E(dia) == [24301, 24301, 24302]
    await h.E("KC.c[0].dt={24301:['2025-02-20','2025-03-05']};0"); assert await h.E(dia) == [24302] * 3, 'a data corrigida vale só nessa fatura'
    await h.E("KC.c[0].dt=null;KC.c[0].fa=0;KC.c[0].fc=26;0"); assert await h.E(dia) == [24301, 24301, 24302], 'dia fixo como antes'


async def t_faturas_antigas_liberam_o_limite(h):
    await abre(h)
    assert await h.E("kUsed(KC.c[0])") == 400
    await h.E("cur={y:2026,m:11};render();document.querySelector('[data-kcol]').click();document.querySelector('#acov .save').click();0")
    assert await h.E("[kUsed(KC.c[0]),kOld(KC.c[0]).length,acAll()[1].b]") == [0, 0, 5000]
    assert await h.E("AC.m.map(function(m){return [m.v,m.d]})") == [[200, '2025-03-05'], [100, '2025-04-05'], [100, '2025-05-05']]


async def t_etiquetas_nao_cobrem_os_campos(h):
    for w in (320, 360, 412):
        await h.pg.set_viewport_size(dict(width=w, height=780))
        await abre(h)
        await h.E("setFs(1.36);KC.c=[];FAT={r:{}};fatCard({banco:'Nubank',fin:'',lim:10450,cur:'BRL',fech:new Date(2025,1,26),venc:new Date(2025,2,5),tx:[]});0"); await h.espera(300)
        r = await h.E("""(function(){var R=function(e){return e.getBoundingClientRect()},V=[].filter.call(document.querySelectorAll('#kcfm .fatag,#kcfm .kc-in,#kcfm .gml,#kcfm .obar'),function(e){return R(e).width}),L=[];
V.forEach(function(a){if(!a.classList.contains('fatag')||a.closest('.obar'))return;V.forEach(function(b){if(a===b||b.contains(a))return;var x=R(a),y=R(b);if(x.left<y.right-1&&y.left<x.right-1&&x.top<y.bottom-1&&y.top<x.bottom-1)L.push(a.textContent+' × '+(b.value||b.textContent))})});return {n:V.length,L:L}})()""")
        assert r['n'] > 8 and not r['L'], (w, r)
