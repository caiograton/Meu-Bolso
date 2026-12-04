"""Correções da 0.2.87, confirmadas no celular."""

async def t_compra_no_cartao_conclui_primeiro_lancamento(h):
    """Uma compra no cartão também conclui "Primeiro lançamento" em Primeiros passos."""
    await h.pronto()
    assert await h.E("fsItems().find(x=>x.k==='entry').d") is False
    await h.E("KC.c=[{id:1,bk:'Santander',br:'m',fin:'1946',lim:5000,fc:5,vc:22,col:'#7B1F2A',pm:'c',x:0,at:1}];KC.b.push({id:KC.n++,c:1,d:'TV',cat:'Conforto',sub:'',v:400,n:4,y:2026,m:10,day:20,seen:0});render()")
    assert await h.E("fsItems().find(x=>x.k==='entry').d") is True, 'a compra no cartão não concluiu Primeiro lançamento'


async def t_meta_em_ingles(h):
    """No cartão da meta, os nomes dos campos acompanham o idioma escolhido (inglês)."""
    await h.pronto("setLang('en');tab='metas';BG.view='eco';render()")
    await h.E("openGoal()"); await h.espera(700)
    lb = await h.E("[...Q('gbg').querySelectorAll('label')].map(l=>l.textContent).join('|')")
    for pt in ['Nome da meta', 'Valor da meta', 'Já guardado', 'Prazo']:
        assert pt not in lb, 'campo em português no app em inglês: ' + lb


async def t_teclado_na_meta_sem_esconder_nem_piscar(h):
    """Com o teclado aberto no cartão da meta, o campo fica visível; ao fechar o teclado, o cartão volta ao lugar."""
    await h.pronto("tab='metas';BG.view='eco';render()")
    await h.E("openGoal()"); await h.espera(700)
    topo = await h.E("Math.round(Q('gbg').querySelector('.sheet').getBoundingClientRect().top)")
    await h.pg.focus('#gt'); await h.pg.set_viewport_size({'width': 412, 'height': 520}); await h.espera(600)
    r = await h.E("Q('gt').getBoundingClientRect().bottom")
    assert r <= 520, 'o campo ficou atrás do teclado (%d)' % r
    await h.E("document.activeElement.blur()"); await h.pg.set_viewport_size({'width': 412, 'height': 892}); await h.espera(600)
    depois = await h.E("Math.round(Q('gbg').querySelector('.sheet').getBoundingClientRect().top)")
    assert abs(depois - topo) <= 2, 'o cartão não voltou ao lugar (%d → %d)' % (topo, depois)


async def t_calendario_so_abre_depois_do_teclado_fechar(h):
    """Tocar no calendário com o teclado aberto fecha o teclado primeiro; o calendário só abre depois."""
    await h.pronto("tab='metas';BG.view='eco';render()")
    await h.E("openGoal()"); await h.espera(700)
    await h.pg.focus('#gt'); await h.pg.set_viewport_size({'width': 412, 'height': 520}); await h.espera(500)
    await h.E("Q('gbg').querySelector('.calb').click()"); await h.espera(80)
    assert not await h.E("Q('calw').classList.contains('open')"), 'o calendário abriu com o teclado ainda aberto'
    assert await h.E("document.activeElement.tagName") != 'INPUT', 'o teclado deveria fechar'
    await h.pg.set_viewport_size({'width': 412, 'height': 892}); await h.espera(700)
    assert await h.E("Q('calw').classList.contains('open')"), 'o calendário não abriu depois que o teclado fechou'


async def t_deslize_nas_cotacoes(h):
    """Em Cotações, deslizar troca de segmento, para com elástico no último e volta para Cartões e depois para a aba anterior."""
    await h.pronto()
    await h.pg.click('nav [data-t=cot]'); await h.espera(300)
    await h.E("KV.v='q';render()"); await h.espera(400)
    st = "[tab,KV.v,COT.seg]"
    seq = [((330, 100), ['cot', 'q', 1]), ((330, 100), ['cot', 'q', 2]), ((330, 100), ['cot', 'q', 2]),
           ((100, 330), ['cot', 'q', 1]), ((100, 330), ['cot', 'q', 0]), ((60, 330), ['cot', '', 0]), ((60, 330), ['lanc', '', 0])]
    for (a, b), esperado in seq:
        await h.arrasta(a, 330, b, 330, passos=8); await h.espera(500)
        assert await h.E(st) == esperado, 'depois de arrastar %s→%s esperava %s, veio %s' % (a, b, esperado, await h.E(st))
