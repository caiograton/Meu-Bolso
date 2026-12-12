"""Correção da 0.2.124, confirmada no celular: a tela de novo cartão não fica cortada embaixo (Salvar cartão e Cancelar sempre alcançáveis)."""


async def t_novo_cartao_nao_corta_embaixo(h):
    """O app abre numa tela mais alta e depois a área útil diminui (barra do Android). Ao abrir Novo cartão e tocar num campo,
    a camada da janela não passa da altura da tela e, rolando até o fim, Cancelar aparece inteiro."""
    await h.pronto()
    await h.pg.set_viewport_size({"width": 412, "height": 800})
    await h.espera(300)
    await h.E("kcForm(null)")
    await h.espera(600)
    await h.toca("#kcfm input")
    await h.espera(400)
    await h.E("document.activeElement.blur()")
    await h.espera(400)
    alt = await h.E("[Math.round(Q('kcfm').getBoundingClientRect().height),innerHeight]")
    assert alt[0] <= alt[1], 'a janela ficou mais alta que a tela (%s > %s)' % tuple(alt)
    await h.E("Q('kcfm').querySelector('.gmc').scrollTop=99999")
    await h.espera(200)
    ok = await h.E("(function(){var b=[...Q('kcfm').querySelectorAll('button')].filter(function(x){return /Cancelar/.test(x.textContent)})[0].getBoundingClientRect();return b.bottom<=innerHeight&&b.top>=0})()")
    assert ok, 'Cancelar ficou fora da tela'
