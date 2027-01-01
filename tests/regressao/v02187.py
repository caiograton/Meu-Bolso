"""Importar com um cartão por vez, carregamento visível e Bancos vazio centralizado."""
from v02171 import DADOS

ABERTOS = "[].filter.call(document.querySelectorAll('.sheet-bg.imd.open,.gmov,#fafat,#qov,#dlp.open'),function(e){return e.getClientRects().length}).map(function(e){return e.id})"
LIMPO = DADOS + "isPlus=function(){return true};IMPS=[];FATS=[];FATNA=[];rules=[];entries=[];KC.c=[];KC.b=[];KC.p={};AC.m=[];AC.s={};AC.a=[];moeda='EUR';window.MX=0;setInterval(function(){MX=Math.max(MX," + ABERTOS + ".length)},30);0"

async def abre(h, x):
    for _ in range(80):
        if await h.E(ABERTOS) == x: return
        await h.espera(60)
    assert 0, '%s em vez de %s' % (await h.E(ABERTOS), x)

async def t_extrato_um_cartao_por_vez(h):
    await h.pronto(LIMPO)
    await h.E("imPick(new File(['Date,Description,Amount,Balance\\n2026-12-01,Salary,1000,1000\\n2026-12-10,Tesco,-600,400\\n'],'aib.csv'));0")
    await h.espera(150); assert await h.E(ABERTOS) == ['dlp'], 'sem tela de carregamento'
    await h.espera(1100); await h.E("imAskQ=function(){return true};Q('imok').click();0"); await h.espera(150); assert await h.E(ABERTOS) == ['dlp']
    await abre(h, ['imvc']); await h.E("document.querySelector('#imvc .save').click();0")
    await abre(h, ['imdone']); await h.E("Q('imdok').click();0"); await abre(h, ['imq'])
    assert await h.E("MX") == 1, 'cartões abertos ao mesmo tempo'

async def t_fatura_um_cartao_por_vez(h):
    await h.pronto(LIMPO)
    await h.E("FAT={r:{ok:true,src:{t:'Data;Valor'},banco:'Nubank',cur:'EUR',lim:3000,fech:new Date(2026,11,3),venc:new Date(2026,11,10),fin:'4821',br:'m',total:84,sig:[],chk:{st:'ok'},tx:[{date:new Date(2026,10,12),desc:'Mercado',v:84,raw:''}]}};fatCard(FAT.r);0")
    await h.espera(300); await h.E("Q('kcfok').click();0"); await abre(h, ['fafat']); await h.E("fatImport()&&0")
    await abre(h, ['acov']); await h.E("Q('acov').querySelector('.save').click();0")  # "Esta fatura já foi paga?" (0.2.196)
    await abre(h, ['imdone']); await h.E("Q('imdok').click();0"); await abre(h, ['qov']); assert await h.E("MX") == 1

async def t_bancos_vazio_centralizado(h):
    await h.pronto(LIMPO + ";tab='cot';render();0")
    d = await h.E("(function(){var a=document.querySelector('.kc-empty svg').getBoundingClientRect(),b=document.querySelector('.kc-empty').getBoundingClientRect();return Math.abs(a.left+a.width/2-b.left-b.width/2)})()")
    assert d < 1, d
    assert await h.E("document.querySelector('.ac-t>div').textContent") == ''

async def t_tabela_de_exemplo_cabe_na_tela(h):
    await h.pronto(LIMPO + ";Q('cbg').classList.add('open');showCfg(10);document.documentElement.style.setProperty('--fs','1.3');xpGuide();0"); await h.espera(500)
    s = await h.E("(function(){var t=document.querySelector('.xp-t').getBoundingClientRect(),q=document.querySelector('.xp-t').parentElement,r=q.getBoundingClientRect();return t.right-(r.right-parseFloat(getComputedStyle(q).paddingRight))})()")
    assert s <= 1, s
