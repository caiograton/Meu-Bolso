"""Correções da 0.2.162, confirmadas no celular: piscada ao abrir Categoria/Subcategoria com o teclado
e "Faculdade" que ficava em português nos outros idiomas."""

IE = "PF.nac='IE';IR.on=true;IR.nat='BR';IR.sf='n';IR.d=[];IR.ie={ec:'sol',ex:[]};render();"
FORM = IE + "(()=>{openSheet();setType('s');Q('fv').value='79,99';Q('fc').value='Custos Fixos';fillSub();Q('fs').value='Saúde';boxes();dxUpd()})()"


async def t_lista_de_categoria_nao_pisca(h):
    """Fechando o teclado o formulário não volta ao topo; a lista abre opaca, fecha na hora e não troca de lado ao rolar."""
    await h.pronto(FORM)
    await h.pg.focus('#fv')
    for a in (800, 650, 540):
        await h.pg.set_viewport_size({'width': 412, 'height': a})
        await h.espera(60)
    await h.espera(300)
    await h.E("document.querySelector('#bg .sheet').scrollTop=260")
    await h.espera(150)
    await h.E("document.activeElement.blur()")
    pos = []
    for a in (560, 590, 610):
        await h.pg.set_viewport_size({'width': 412, 'height': a})
        await h.espera(60)
        pos.append(await h.E("[document.querySelector('#bg .lcbd').scrollTop+document.querySelector('#bg .sheet').scrollTop,Q('bfc').getBoundingClientRect().bottom<innerHeight]"))
    assert min(p[0] for p in pos) > 100 and all(p[1] for p in pos), 'o formulário voltou ao topo ao fechar o teclado: %s' % pos  # desde a 0.2.179 o app muda de altura uma vez só
    await h.pg.set_viewport_size({'width': 412, 'height': 892})
    await h.E("document.querySelector('#bg .lcbd').scrollTop=0")
    await h.espera(200)
    await h.E("window.OP=[];(function f(){var l=Q('ofc');if(!l.hidden)OP.push(+getComputedStyle(l).opacity);requestAnimationFrame(f)})();Q('bfc').click()")
    await h.espera(300)
    op = await h.E("OP")
    assert op and min(op) == 1, 'a lista abriu transparente: %s' % op[:8]
    lados = []
    for y in range(0, 90, 30):
        await h.E("document.querySelector('#bg .lcbd').scrollTop=%d" % y)
        await h.espera(60)
        lados.append(await h.E("Q('ofc').hidden?'':Q('ofc').classList.contains('flup')"))
    assert len({x for x in lados if x != ''}) == 1, 'a lista trocou de lado: %s' % lados
    await h.E("OP=[];Q('bfc').click()")
    await h.espera(250)
    assert await h.E("Q('ofc').hidden&&!document.querySelector('.flghost')&&OP.every(o=>o===1)"), 'a lista não fechou na hora'


async def t_faculdade_traduzida(h):
    """O nome Faculdade das regras da Irlanda aparece no idioma do app."""
    await h.pronto(IE)
    # o build troca as regras pelas do sigillum-leitores, onde o nome é "Faculdade" sem caractere invisível
    assert await h.E("[irRg('IE').tipos.edu.nome,TT('Faculdade')==='Faculdade']") == ['Faculdade', False], 'Faculdade ficou em português'
t_faculdade_traduzida.lingua = 'en-US'
