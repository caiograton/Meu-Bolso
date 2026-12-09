"""Correções da 0.2.106, confirmadas no celular: trocas de tela sem espera em fila."""


async def t_orcamento_economia_troca_no_toque(h):
    """Em Metas, tocar em Economia troca o conteúdo na hora (antes esperava o destaque deslizar, ~0,25 s)."""
    await h.pronto("tab='metas';FXV='metas';render()")
    await h.E("window.__t0=0;new MutationObserver(function(){if(!__t0&&BG.view==='eco')__t0=performance.now()}).observe(Q('main'),{childList:true,subtree:true})")
    t = await h.E("performance.now()")
    await h.toca('[data-bv="eco"]')
    await h.espera(500)
    dt = await h.E("__t0") - t
    assert 0 < dt < 400, 'o conteúdo demorou %d ms para trocar' % dt
    r = await h.E("[...document.querySelectorAll('#main .seg [data-bv]')].map(b=>b.classList.contains('on')).join()+'|'+document.querySelectorAll('.segpill').length")
    assert r == 'false,true|0', 'Economia não ficou marcada ou o destaque ficou na tela: ' + r


async def t_orcamento_economia_conteudo_antes_do_destaque(h):
    """O conteúdo novo já está na tela enquanto o destaque ainda desliza."""
    await h.pronto("tab='metas';FXV='metas';render()")
    await h.toca('[data-bv="eco"]')
    await h.espera(40)
    r = await h.E("BG.view+'|'+document.querySelectorAll('.segpill').length")
    assert r.startswith('eco|'), 'a tela ainda não tinha trocado enquanto o destaque deslizava: ' + r


async def t_cotacoes_deslize_troca_na_hora(h):
    """Nas Cotações, deslizar de Moedas para Cripto troca na hora e deixa Cripto marcada, sem destaque sobrando."""
    await h.pronto("tab='cot';FXV='cot';render()")
    await h.toca('[data-kcq]')
    await h.espera(800)
    await h.arrasta(330, 600, 80, 600)
    await h.espera(40)
    assert await h.E("COT.seg") == 1, 'a troca para Cripto não aconteceu logo ao soltar'
    await h.espera(500)
    r = await h.E("[...document.querySelectorAll('#main .seg [data-cs]')].map(b=>b.classList.contains('on')).join()+'|'+document.querySelectorAll('.segpill').length")
    assert r == 'false,true,false|0', r
