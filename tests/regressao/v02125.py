"""Correções da 0.2.125, confirmadas no celular: no Novo lançamento nada aparece depois dos botões, nada passa por trás do título
e o campo em que se digita fica à vista com o teclado."""

INFO = ("(()=>{var s=document.querySelector('#bg .sheet'),b=s.querySelector('.lcbd'),f=s.querySelector('.lcft').getBoundingClientRect(),"
        "hd=s.querySelector('.lchd').getBoundingClientRect(),br=b.getBoundingClientRect();return {ft:f.top,hb:hd.bottom,bt:br.top,bb:br.bottom}})()")


async def _abre(h):
    await h.pronto()
    await h.E("Q('fab').click()")
    await h.espera(800)


async def t_nada_depois_dos_botoes(h):
    """Rolando a Saída até o fim, todos os campos (inclusive Repetir todo mês) ficam acima de Salvar lançamento, dentro do cartão."""
    await _abre(h)
    await h.E("document.querySelector('#bg .lcbd').scrollTop=99999")
    await h.espera(200)
    i = await h.E(INFO)
    fora = await h.E("(()=>{var f=document.querySelector('#bg .lcft');return [...document.querySelectorAll('#bg .sheet *')].filter(x=>!f.contains(x)&&x.offsetParent&&x.getBoundingClientRect().height>0&&x.getBoundingClientRect().top>=f.getBoundingClientRect().bottom-1).map(x=>x.id||x.className).slice(0,3)})()")
    assert not fora, 'há coisas do cartão depois dos botões: %s' % fora
    c = await h.E("Q('ff').getBoundingClientRect().bottom")
    assert c <= i['bb'] + 1 and i['bb'] <= i['ft'] + 1, 'Repetir todo mês ficou fora do meio do cartão'


async def t_nada_passa_por_tras_do_titulo(h):
    """O título e a barra Saída/Entrada não ficam por cima dos campos: o meio que rola começa abaixo deles e recorta o que sobe."""
    await _abre(h)
    await h.E("document.querySelector('#bg .lcbd').scrollTop=60")
    await h.espera(200)
    i = await h.E(INFO)
    assert i['bt'] >= i['hb'] - 1, 'a parte que rola começa por baixo do título'
    assert await h.E("getComputedStyle(document.querySelector('#bg .lcbd')).overflowY") == 'auto'


async def t_campo_a_vista_com_teclado(h):
    """Com o teclado aberto (tela menor), o cartão cabe na tela e o campo em que se digita aparece no meio do cartão."""
    await _abre(h)
    for campo, fim in (('fv', 0), ('fn', 1)):
        await h.pg.set_viewport_size({"width": 412, "height": 892})
        await h.espera(300)
        await h.E("document.querySelector('#bg .lcbd').scrollTop=%s;Q(%r).focus()" % ('99999' if not fim else '0', campo))
        await h.pg.set_viewport_size({"width": 412, "height": 500})
        await h.espera(500)
        i = await h.E(INFO)
        r = await h.E("(()=>{var q=Q(%r).getBoundingClientRect();return [q.top,q.bottom,document.querySelector('#bg .sheet').getBoundingClientRect().top]})()" % campo)
        assert r[2] >= 0, 'o cartão saiu pelo topo da tela com o teclado'
        assert r[0] >= i['bt'] - 1 and r[1] <= i['bb'] + 1, 'o campo %s ficou escondido com o teclado' % campo
