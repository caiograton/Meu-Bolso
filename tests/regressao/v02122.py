"""Correções confirmadas no celular (0.2.119–0.2.122, valendo para o cartão refeito na 0.2.125): cantos do Novo lançamento
sempre arredondados e elástico também na Entrada."""


async def _abre(h):
    await h.pronto()
    await h.E("Q('fab').click()")
    await h.espera(800)


async def t_cantos_sempre_arredondados(h):
    """O cartão que tem os cantos arredondados não rola (quem rola é só o meio); assim o Android não perde os cantos."""
    await _abre(h)
    c = await h.E("(()=>{var s=document.querySelector('#bg .sheet'),b=s.querySelector('.lcbd'),cs=getComputedStyle(s),cb=getComputedStyle(b);"
                  "return [parseFloat(cs.borderTopLeftRadius),cs.overflowY,cb.overflowY,parseFloat(cb.borderTopLeftRadius)||0,s.scrollHeight<=s.clientHeight+1]})()")
    assert c[0] > 0, 'o cartão perdeu os cantos arredondados'
    assert c[1] == 'hidden' and c[4], 'o próprio cartão arredondado está rolando'
    assert c[2] == 'auto' and c[3] == 0, 'o meio do cartão não é a parte que rola'


async def t_elastico_na_entrada(h):
    """Na Entrada (tudo cabe), empurrar para cima estica o cartão e, ao soltar, ele volta à altura de antes."""
    await _abre(h)
    await h.E("setType('e')")
    await h.espera(400)
    h0 = await h.E("document.querySelector('#bg .sheet').offsetHeight")
    await h.arrasta(206, 640, 206, 420, passos=10, soltar=False)
    await h.espera(80)
    h1 = await h.E("document.querySelector('#bg .sheet').offsetHeight")
    await h.solta()
    await h.espera(600)
    h2 = await h.E("document.querySelector('#bg .sheet').offsetHeight")
    assert h0 < h1 <= h0 + 64, 'o elástico não esticou na Entrada (ou passou do limite): %s → %s' % (h0, h1)
    assert h2 == h0, 'o cartão não voltou à altura (%s → %s)' % (h0, h2)
