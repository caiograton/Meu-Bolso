"""Correções da 0.2.144, confirmadas no celular: "Marcar todas como lidas" fica parado no rodapé do balão dos avisos
(não acompanha a rolagem nem o elástico) e um aviso já lido, arrastado para a esquerda, não mostra a faixa dourada."""

AVISOS = ("var a=avLoad();for(var i=0;i<8;i++)a.unshift({id:'t'+i,ty:'nov',t:'Aviso de teste '+i,x:'Texto do aviso para o teste.',"
          "at:Date.now()-i*6e4,r:i>=4});avSave(a);avBadge();avPage(false)")


async def t_marcar_todas_fica_parado(h):
    """O botão fica fora da lista que rola e não se mexe ao rolar nem no elástico do fim."""
    await h.pronto(AVISOS)
    await h.espera(500)
    fora = await h.E("!!Q('avall')&&!Q('avall').closest('.cfb')")
    assert fora, 'o botão voltou para dentro da lista'
    y0 = await h.E("Q('avall').getBoundingClientRect().top")
    c = await h.E("(()=>{var r=document.querySelector('#avpg .cfb').getBoundingClientRect();return [r.left+r.width/2,r.top+r.height*.75,r.top+r.height*.2]})()")
    for _ in range(2):
        await h.arrasta(c[0], c[1], c[0], c[2], 12)
        await h.espera(400)
    await h.arrasta(c[0], c[1], c[0], c[2], 12, soltar=False)
    y1 = await h.E("Q('avall').getBoundingClientRect().top")
    await h.solta()
    await h.espera(500)
    y2 = await h.E("Q('avall').getBoundingClientRect().top")
    assert abs(y1 - y0) < 1 and abs(y2 - y0) < 1, 'o botão se mexeu: %s → %s → %s' % (y0, y1, y2)


async def t_aviso_lido_sem_faixa_dourada(h):
    """Arrastado para a esquerda, o aviso lido só cede um pouco (até 16 px), sem o fundo de "Marcar como lido"."""
    await h.pronto(AVISOS)
    await h.espera(500)
    c = await h.E("(()=>{var it=document.querySelector('#avpg .av-it:not(.nw)');it.scrollIntoView({block:'center'});var r=it.getBoundingClientRect();return [r.right-30,r.top+r.height/2,r.left+40]})()")
    await h.espera(300)
    await h.arrasta(c[0], c[1], c[2], c[1], 14, soltar=False)
    r = await h.E("(()=>{var it=document.querySelector('#avpg .av-it:not(.nw)'),w=it.closest('.avsw'),m=/translateX\\((-?[\\d.]+)px\\)/.exec(it.style.transform);"
                  "return [w.classList.contains('lf'),getComputedStyle(w.querySelector('.avbg')).opacity,m?+m[1]:0]})()")
    await h.solta()
    await h.espera(400)
    assert not r[0], 'o fundo de "Marcar como lido" apareceu no aviso lido'
    assert float(r[1]) == 0, 'o fundo do aviso lido ficou visível (opacidade %s)' % r[1]
    assert -16.5 <= r[2] <= 0, 'o aviso lido foi longe demais: %s px' % r[2]
