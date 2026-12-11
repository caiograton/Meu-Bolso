"""Correção da 0.2.114, confirmada no celular: no Gerar extrato o destaque bordô desliza (antes dava um corte seco)."""

PILL = "(function(){var d=document.querySelector('#ext .segpill');return d?Math.round(new DOMMatrix(getComputedStyle(d).transform).m41):-1})()"


async def t_extrato_toque_desliza(h):
    """Tocar em Entradas: o destaque passa por posições do meio antes de chegar, e no fim fica só Entradas marcada."""
    await h.pronto("exOpen()")
    await h.espera(500)
    await h.E("window.__px=[];(function f(){__px.push(%s);if(__px.length<40)requestAnimationFrame(f)})()" % PILL)
    await h.toca('#ext [data-et="e"]')
    await h.espera(700)
    px = [x for x in await h.E("__px") if x >= 0]
    meio = [x for x in px if 5 < x < max(px) - 5] if px else []
    assert px and meio, 'o destaque não deslizou (posições vistas: %s)' % px
    r = await h.E("[...document.querySelectorAll('#ext>button')].map(b=>b.classList.contains('on')).join()+'|'+document.querySelectorAll('.segpill').length+'|'+EX.t")
    assert r == 'false,true,false|0|e', r


async def t_extrato_deslize_acompanha_dedo(h):
    """Deslizar o dedo: o destaque segue o dedo no meio do caminho e, ao soltar, assenta na opção certa."""
    await h.pronto("exOpen()")
    await h.espera(500)
    await h.E("exSet(Q('ext').querySelectorAll(':scope>button')[2])")
    await h.espera(500)
    r = await h.E("""(function(){var el=Q('ext'),b=el.getBoundingClientRect(),y=b.top+b.height/2,mk=function(x){return new Touch({identifier:1,target:el,clientX:x,clientY:y})},
     fire=function(t,x){el.dispatchEvent(new TouchEvent(t,{bubbles:true,cancelable:true,touches:x==null?[]:[mk(x)],changedTouches:[mk(x==null?200:x)]}))};
     fire('touchstart',120);fire('touchmove',150);fire('touchmove',200);var meio=%s;fire('touchend',null);return meio})()""" % PILL)
    assert 0 < r < 240, 'o destaque não acompanhou o dedo (posição %s)' % r
    await h.espera(600)
    r = await h.E("EX.t+'|'+[...document.querySelectorAll('#ext>button')].map(b=>b.classList.contains('on')).join()+'|'+document.querySelectorAll('.segpill').length")
    assert r == 'e|false,true,false|0', 'depois de soltar, a opção certa não ficou marcada: ' + r
