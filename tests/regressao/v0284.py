"""Correções da 0.2.84, confirmadas no celular."""

async def t_botao_mais_parado_ao_deslizar_abas(h):
    """O "+" não desliza junto com a página ao arrastar entre abas: fica parado e só esmaece."""
    await h.pronto()
    x0 = await h.E("Q('fab').getBoundingClientRect().left")
    y0 = await h.E("Q('fab').getBoundingClientRect().top")
    await h.arrasta(330, 500, 150, 500, soltar=False)
    meio = await h.E("[Q('fab').getBoundingClientRect().left,Q('fab').getBoundingClientRect().top,+getComputedStyle(Q('fab')).opacity]")
    await h.solta(); await h.espera(700)
    assert abs(meio[0] - x0) < 1 and abs(meio[1] - y0) < 1, 'o + se moveu durante o arraste: %s -> %s' % ((x0, y0), meio[:2])
    assert meio[2] < 1, 'o + deveria esmaecer durante o arraste'
    assert await h.E("tab") == 'lanc', 'o arraste deveria levar para Transações'
    fim = await h.E("[Q('fab').getBoundingClientRect().left,Q('fab').getBoundingClientRect().top]")
    assert abs(fim[0] - x0) < 1 and abs(fim[1] - y0) < 1, 'o + mudou de lugar na aba nova'


async def t_lembrete_para_lancar_no_idioma_do_app(h):
    """"Lembrete para lançar" aparece em português no app em português e em inglês no app em inglês."""
    await h.pronto()
    await h.E("Q('cbg').classList.add('open');showCfg(13)"); await h.espera(400)
    pt = await h.E("Q('rmlrow').querySelector('b').textContent")
    assert 'Lembrete para lançar' in pt, 'em português veio: ' + pt
    await h.E("setLang('en');showCfg(13)"); await h.espera(500)
    en = await h.E("Q('rmlrow').querySelector('b').textContent")
    assert 'Reminder to log' in en and 'Lembrete' not in en, 'em inglês veio: ' + en


async def t_voltar_fecha_balao_de_avisos(h):
    """O voltar do Android e o toque fora fecham o balão de Avisos (sininho)."""
    await h.pronto()
    await h.pg.click('#avbell'); await h.espera(500)
    assert await h.E("!!Q('avpg')"), 'o balão de Avisos não abriu'
    await h.E("goBack()"); await h.espera(500)
    assert not await h.E("!!Q('avpg')"), 'o voltar não fechou o balão de Avisos'
    await h.pg.click('#avbell'); await h.espera(500)
    await h.pg.mouse.click(5, 600); await h.espera(500)
    assert not await h.E("!!Q('avpg')"), 'tocar fora não fechou o balão de Avisos'


async def t_voltar_passo_a_passo_nas_configuracoes(h):
    """Nas Configurações, o voltar volta uma página de cada vez (Notificações → menu), sem fechar tudo."""
    await h.pronto()
    await h.pg.click('#cfg'); await h.espera(500)
    await h.pg.click('#clist [data-cv="13"]'); await h.espera(500)
    assert await h.E("CFGV") == 13, 'não abriu Notificações'
    await h.E("goBack()"); await h.espera(450)
    assert await h.E("CFGV") == 0, 'deveria voltar ao menu das Configurações'
    assert await h.E("Q('cbg').classList.contains('open')"), 'as Configurações não deveriam fechar'
