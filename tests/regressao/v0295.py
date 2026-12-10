"""Correções da 0.2.95, confirmadas no celular."""

PRONTO_PP = ("lgAccept();OB={st:7,done:1,wel:0,ph:'E',ft:'s',pp:{v:{lanc:1,cot:1,metas:1,cfg:1},n:0,t:0,f:Date.now()-5*864e5},fs2:{}};obSave();"
             "document.querySelectorAll('#ob,#obwel,.gmov,#rmsh,#tpsh').forEach(x=>x.remove());tab='lanc';render()")
FIM_TUTORIAIS = "try{localStorage.removeItem('tucel')}catch(e){};TUCEL=true;tab='resumo';render();tuAfterTour()"


async def t_esta_gostando_espera_o_parabens_dos_tutoriais(h):
    """"Está gostando do Sigillum?" nunca abre por cima do parabéns dos tutoriais: aparece depois de "Começar a usar"."""
    await h.espera(1300); await h.E(PRONTO_PP); await h.espera(300)
    await h.E(FIM_TUTORIAIS); await h.espera(1500)
    assert await h.E("!!Q('celw')"), 'o parabéns dos tutoriais não apareceu'
    assert not await h.E("!!Q('ppd')"), 'o "Está gostando" abriu por cima do parabéns'
    await h.E("Q('celok').click()"); await h.espera(1300)
    assert await h.E("!Q('celw')&&!!Q('ppd')"), 'o "Está gostando" não apareceu depois de Começar a usar'


async def t_esta_gostando_na_proxima_abertura(h):
    """Se o app fecha com o parabéns na tela, o "Está gostando" aparece na próxima abertura, no Resumo."""
    await h.espera(1300); await h.E(PRONTO_PP); await h.espera(300)
    await h.E(FIM_TUTORIAIS); await h.espera(1500)
    await h.pg.reload(); await h.espera(3500)
    assert await h.E("[tab,!!Q('celw'),!!Q('ppd')]") == ['resumo', False, True], 'não apareceu ao reabrir o app'
