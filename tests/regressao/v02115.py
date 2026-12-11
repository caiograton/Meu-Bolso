"""Correções da 0.2.115, confirmadas no celular: o extrato não pisca ao gerar de novo e não mostra mais a mensagem verde depois de baixar."""

MON = ("window.__f=[];(function f(){var sh=Q('exw').querySelector('.sheet');"
       "__f.push(Math.round(sh.getBoundingClientRect().height)+'|'+(Q('exprev').hidden?0:1)+'|'+Q('exgo').textContent);"
       "if(__f.length<90)requestAnimationFrame(f)})()")
FS = ("window.Capacitor={isNativePlatform:function(){return true},isPluginAvailable:function(k){return k==='FileSave'},"
      "Plugins:{FileSave:{save:async function(){return{uri:'content://media/external/downloads/7',name:'Extrato-teste.pdf',open:true,size:1234}},"
      "check:async function(){return{ok:false}}}}};plGate=function(){return true}")


async def t_gerar_de_novo_nao_pisca(h):
    """Depois de mudar O que incluir e gerar de novo, o cartão, a linha Visualizar/Baixar e o botão não mudam em nenhum quadro."""
    await h.pronto("exOpen()")
    await h.espera(500)
    await h.E("Q('exgo').click()")
    await h.espera(900)
    await h.E("exSet(Q('ext').querySelectorAll(':scope>button')[1])")
    await h.espera(500)
    await h.E(MON)
    await h.E("window.__m=[];var v=function(){__m.push((Q('exprev').hidden?0:1)+'|'+Q('exgo').textContent)};new MutationObserver(v).observe(Q('exprev'),{attributes:true,attributeFilter:['hidden']});new MutationObserver(v).observe(Q('exgo'),{childList:true,characterData:true,subtree:true})")
    await h.E("Q('exgo').click()")
    await h.espera(1600)
    f = sorted(set(await h.E("__f")))
    assert len(f) == 1 and f[0].split('|')[1] == '1', 'o cartão mudou enquanto gerava de novo: %s' % f
    m = sorted(set(await h.E("__m")))
    assert len(m) <= 1 and all(x.startswith('1|') for x in m), 'a linha Visualizar/Baixar ou o texto do botão mudaram por um instante (piscada): %s' % m
    assert await h.E("!!EX.blob&&EX.t==='e'&&!Q('exprev').inert"), 'o extrato novo não ficou pronto'


async def t_baixar_sem_mensagem_verde(h):
    """Baixar o PDF (folha e pré-visualização): só a janela do download aparece; nenhuma mensagem embaixo."""
    await h.pronto("exOpen()")
    await h.espera(500)
    await h.E(FS)
    await h.E("Q('exgo').click()")
    await h.espera(900)
    await h.E("Q('expdf').click()")
    await h.espera(800)
    r = await h.E("Q('dlp').classList.contains('open')+'|'+Q('exmsg').textContent")
    assert r == 'true|', 'na folha: ' + r
    await h.E("dlHide();Q('exv').hidden=false;Q('exvp').click()")
    await h.espera(800)
    r = await h.E("Q('dlp').classList.contains('open')+'|'+Q('exvm').textContent")
    assert r == 'true|', 'na pré-visualização: ' + r
