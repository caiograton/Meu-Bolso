"""Correções da 0.2.136, confirmadas no celular: o Fechar do Lançamento rápido só responde perto da palavra, e o título não repete a animação ao fechar o teclado."""


async def t_fechar_rapido_so_perto_da_palavra(h):
    """Tocar na lateral do cartão, na altura do Fechar, não fecha o Lançamento rápido; a área do botão fica bem menor que a linha."""
    await h.pronto()
    await h.E("qkOpen(true)")
    await h.espera(1200)
    r = await h.E("(function(){var b=Q('qkx').getBoundingClientRect(),s=Q('qkx').parentElement.getBoundingClientRect();return [b.width,b.height,s.width,b.left,b.top]})()")
    assert r[0] < r[2] * 0.45, 'a área do Fechar ocupa quase a linha toda: %s' % r
    assert r[1] >= 44, 'a área do Fechar ficou baixa demais para o toque: %s' % r
    await h.pg.mouse.click(r[3] - 30, r[4] + r[1] / 2)
    await h.espera(300)
    assert await h.E("QK.open"), 'tocar na lateral fechou o Lançamento rápido'


async def t_titulo_rapido_nao_reanima(h):
    """O título não some nem reaparece com o teclado: o bordô é fixo e só o cartão sobe e desce por cima dele (0.2.138)."""
    await h.pronto()
    await h.E("qkOpen(true)")
    await h.espera(1200)
    L = "(function(){var t=document.querySelector('#qkw .qkhd'),r=t.getBoundingClientRect();return [getComputedStyle(t).display,Math.round(r.top),getComputedStyle(Q('qkti')).fontSize,getComputedStyle(t).animationName,Math.round(document.querySelector('#qkw .sheet.qk').getBoundingClientRect().top)]})()"
    a = await h.E(L)
    vw = h.pg.viewport_size
    await h.pg.set_viewport_size({'width': vw['width'], 'height': vw['height'] - 300})
    await h.espera(200)
    b = await h.E(L)
    await h.pg.set_viewport_size(vw)
    await h.espera(200)
    c = await h.E(L)
    assert b[4] < a[4] - 200, 'o cartão não subiu com o teclado: %s %s' % (a, b)
    assert a[:3] == b[:3] == c[:3], 'o título mudou com o teclado (some, sai do lugar ou muda de tamanho): %s %s %s' % (a, b, c)
    assert c[3] == a[3], 'o título repetiu a animação ao fechar o teclado: %s %s' % (a, c)
