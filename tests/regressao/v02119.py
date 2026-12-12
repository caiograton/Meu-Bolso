"""Correções da 0.2.119, confirmadas no celular: Bluetooth desligado sem piscar (pede para ligar), voltar arrastando no Perfil
começando em cima dos campos e Avisos encolhendo suave."""

SEED = ("(function(){var n=new Date(),y=n.getFullYear(),m=n.getMonth();"
        "[['s','Alimentação','Mercado','Lidl',62.4,11],['e','','Salário','Salário',2400,9],['s','Lazer','','Cinema',18.5,8]]"
        ".forEach(function(r){entries.push({id:nid++,t:r[0],cat:r[1],sub:r[2],desc:r[3],val:r[4],goal:'',cc:null,rate:1,y:y,m:m,day:Math.min(r[5],n.getDate())})});render()})()")


async def t_bluetooth_desligado_pede_para_ligar(h):
    """Com o Bluetooth desligado, aparece o aviso com Ligar o Bluetooth (sem abrir e fechar a tela do QR); ligando, a troca segue."""
    await h.pronto("permGate=async function(){return true};window.LIGOU=0;window.SEGUIU=0;"
                   "cxNb=function(){return{bt:async function(){return{on:false}},btEnable:async function(){LIGOU=1;return{on:true}}}}")
    await h.E("cxNbPerm(function(){SEGUIU=1}).then(function(r){window.R=r})")
    await h.espera(500)
    assert await h.E("!!Q('cxd-bt')"), 'o aviso do Bluetooth não apareceu'
    assert not await h.E("!!document.querySelector('#cxp-host')"), 'a tela do QR abriu com o Bluetooth desligado'
    assert await h.E("R") is False
    await h.E("Q('cxbt').click()")
    await h.espera(300)
    assert await h.E("LIGOU===1&&SEGUIU===1&&!Q('cxd-bt')"), 'Ligar o Bluetooth não ligou nem seguiu com a troca'


async def t_perfil_volta_arrastando_sobre_os_campos(h):
    """Na página Perfil, arrastar para a direita começando em cima de um campo volta para a página anterior."""
    await h.pronto()
    await h.toca('#cfg')
    await h.espera(800)
    await h.E("showCfg(3)")
    await h.espera(500)
    r = await h.E("(()=>{var e=[...document.querySelectorAll('#cfb input:not([type=hidden]):not([type=range])')].find(x=>x.offsetParent);var q=e.getBoundingClientRect();return [Math.max(30,q.left+8),q.top+q.height/2]})()")
    await h.arrasta(r[0], r[1], r[0] + 250, r[1], passos=12)
    await h.espera(500)
    assert await h.E("CFGV") != 3, 'arrastar sobre o campo não voltou'


async def t_avisos_encolhem_suave(h):
    """Ao dispensar um aviso, o balão de Avisos diminui aos poucos, em vários quadros (antes encolhia de uma vez)."""
    await h.pronto(SEED)
    await h.E("avPage()")
    await h.espera(700)
    assert await h.E("!!document.querySelector('#avpg .av-x')"), 'não há aviso para dispensar'
    await h.E("window.__a=[];(function f(){var b=Q('avpg')&&Q('avpg').querySelector('.avb');if(b)__a.push(Math.round(b.getBoundingClientRect().height));if(__a.length<70)requestAnimationFrame(f)})();"
              "document.querySelector('#avpg .av-x').click()")
    await h.espera(1400)
    a = await h.E("__a")
    salto = max(abs(a[i + 1] - a[i]) for i in range(len(a) - 1))
    assert a[-1] < a[0], 'o balão não diminuiu'
    assert len(set(a)) >= 6 and salto <= 45, 'o balão encolheu de uma vez (maior salto %spx)' % salto
