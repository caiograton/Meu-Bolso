"""Correções da 0.2.141, confirmadas no celular: o título do Lançamento rápido não desce depois de abrir e fechar o teclado,
a cor do tema não aparece acima da onda, e a tela fica como no vídeo aprovado (título encostado na onda)."""

G = ("(function(){var w=Q('qkw'),t=document.querySelector('#qkw .qkhd').getBoundingClientRect(),s=w.querySelector('.sheet.qk').getBoundingClientRect(),"
     "c=w.querySelector('.qkcur').getBoundingClientRect();return [Math.round(t.top),Math.round(t.bottom),Math.round(s.top),Math.round(c.bottom)]})()")


async def _abre(h):
    await h.pronto()
    await h.E("qkOpen(true)")
    await h.espera(1300)


async def _teclado(h, vw, fecha_com_barra):
    """Como no Samsung: foco antes do teclado, a janela encolhe em passos e, ao fechar, um quadro com a barra de navegação a mais."""
    await h.E("Q('qkv').focus()")
    for i in range(1, 9):
        await h.pg.set_viewport_size({'width': vw['width'], 'height': round(vw['height'] - 300 * i / 8)})
        await h.espera(20)
    await h.E("document.activeElement.blur()")
    for i in range(7, 0, -1):
        await h.pg.set_viewport_size({'width': vw['width'], 'height': round(vw['height'] - 300 * i / 8)})
        await h.espera(20)
    if fecha_com_barra:
        await h.pg.set_viewport_size({'width': vw['width'], 'height': vw['height'] + 48})
        await h.espera(30)
    await h.pg.set_viewport_size(vw)
    await h.espera(700)


async def t_titulo_rapido_nao_desce_depois_do_teclado(h):
    """Abrir e fechar o teclado (com o quadro extra da barra de navegação do Samsung) não muda o lugar do título nem o fim do bordô."""
    await _abre(h)
    vw = h.pg.viewport_size
    a = await h.E(G)
    for _ in range(2):
        await _teclado(h, vw, True)
        b = await h.E(G)
        assert b == a, 'o título ou o bordô mudaram depois do teclado: antes %s, depois %s' % (a, b)
    assert a[3] == a[2], 'o bordô não termina na onda do cartão: %s' % a


async def t_cor_do_tema_so_abaixo_da_onda(h):
    """A linha dourada da onda do cartão é só traço: não é preenchida com a cor do tema (fazia uma faixa reta acima da curva)."""
    await _abre(h)
    r = await h.E("[].map.call(document.querySelectorAll('#qkw .qkow path'),function(p){return getComputedStyle(p).fill})")
    assert r[0] != 'none', 'a forma de baixo da onda ficou sem cor: %s' % r
    assert r[1] == 'none', 'a linha dourada está preenchida com a cor do tema: %s' % r


async def t_titulo_encostado_na_onda(h):
    """Como no vídeo aprovado: o bloco do título termina na onda do cartão (antes ficava 40 px acima)."""
    await _abre(h)
    a = await h.E(G)
    assert abs(a[1] - a[2]) <= 2, 'o título não termina na onda: fim do título %s, onda %s' % (a[1], a[2])
