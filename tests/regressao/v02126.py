"""Correções da 0.2.126, confirmadas no celular: o elástico tem limite (não estica sem fim) e o gesto para o lado não fica preso."""

SH = "document.querySelector('#bg .sheet').getBoundingClientRect().height"


async def _t(h, tipo, pts):
    await h.cdp.send('Input.dispatchTouchEvent', {'type': tipo, 'touchPoints': pts})


async def _abre(h):
    await h.pronto()
    await h.E("Q('fab').click()")
    await h.espera(800)


async def t_elastico_nao_estica_sem_fim(h):
    """Segurar e forçar para cima, rolar um pouco no meio, pôr outro dedo ou puxar várias vezes seguidas: nunca passa de 64 px e sempre volta."""
    await _abre(h)
    bd = "document.querySelector('#bg .lcbd')"
    h0 = await h.E(SH)
    for r in range(3):
        await h.E(bd + ".scrollTop=99999")
        await _t(h, 'touchStart', [{'x': 200, 'y': 650}])
        for i in range(1, 12):
            await _t(h, 'touchMove', [{'x': 200, 'y': 650 - i * 20}])
            await h.espera(16)
        await h.E(bd + ".scrollTop-=30")
        for i in range(12, 30):
            await _t(h, 'touchMove', [{'x': 200, 'y': max(20, 650 - i * 20)}])
            await h.espera(16)
        assert await h.E(SH) <= h0 + 64 + 1, 'o elástico passou do limite segurando'
        if r == 1:
            await _t(h, 'touchStart', [{'x': 200, 'y': 60}, {'x': 100, 'y': 300}])
            await h.espera(30)
        await h.solta()
        await h.espera(500)
    for r in range(5):
        await h.E(bd + ".scrollTop=99999")
        await h.arrasta(200, 650, 200, 350, passos=8)
        await h.espera(60)
    await h.espera(600)
    assert await h.E(SH) == h0, 'o cartão ficou com espaço a mais (%s → %s)' % (h0, await h.E(SH))


async def t_gesto_lateral_nao_trava(h):
    """Se o sistema interrompe o deslizar Saída/Entrada (na ponta ou no meio) ou entra outro dedo, o destaque volta ao lugar sozinho."""
    await _abre(h)
    pill = "!!document.querySelector('#bg .segpill')"
    await _t(h, 'touchStart', [{'x': 150, 'y': 560}])
    for i in range(1, 10):
        await _t(h, 'touchMove', [{'x': 150 + i * 15, 'y': 560}])
        await h.espera(16)
    await _t(h, 'touchCancel', [])
    await h.espera(500)
    assert not await h.E(pill) and await h.E("type") == 's', 'ficou preso na ponta depois de interrompido'
    await _t(h, 'touchStart', [{'x': 300, 'y': 560}])
    for i in range(1, 8):
        await _t(h, 'touchMove', [{'x': 300 - i * 12, 'y': 560}])
        await h.espera(16)
    await _t(h, 'touchCancel', [])
    await h.espera(500)
    assert not await h.E(pill) and await h.E("type") == 's', 'ficou preso no meio depois de interrompido'
    await _t(h, 'touchStart', [{'x': 300, 'y': 560}])
    for i in range(1, 6):
        await _t(h, 'touchMove', [{'x': 300 + i * 15, 'y': 560}])
        await h.espera(16)
    await _t(h, 'touchStart', [{'x': 375, 'y': 560}, {'x': 100, 'y': 400}])
    await h.espera(30)
    await h.solta()
    await h.espera(500)
    assert not await h.E(pill), 'ficou preso com dois dedos'
