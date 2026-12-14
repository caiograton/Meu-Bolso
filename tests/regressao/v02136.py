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
    """Depois da abertura, o título que some com o teclado volta sem rodar a animação de entrada de novo."""
    await h.pronto()
    await h.E("qkOpen(true)")
    await h.espera(1200)
    a = await h.E("(function(){var t=document.querySelector('#qkw .qkhd');t.style.display='none';t.offsetHeight;t.style.display='';return getComputedStyle(t).animationName})()")
    assert a == 'none', 'o título roda a animação de entrada de novo ao reaparecer: %s' % a
