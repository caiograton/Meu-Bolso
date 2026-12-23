"""Correções da 0.2.169, confirmadas no celular: o cartão central sumia e pulava quando o teclado abria e fechava."""

GRAVA = ("window.LK=[];window.RK=1;(function f(){if(!RK)return;var o=document.querySelector('.gmov'),c=o.querySelector('.gmc')||o.firstElementChild;"
         "LK.push(Math.round(c.getBoundingClientRect().top)+'/'+Math.round(o.getBoundingClientRect().height));requestAnimationFrame(()=>setTimeout(f))})()")


async def t_cartao_parado_com_o_teclado(h):
    """O Android passa por alturas erradas (com e sem a barra de botões): o cartão não segue e o fundo não muda."""
    await h.pg.set_viewport_size(dict(width=360, height=708))
    await h.pg.reload()  # o app precisa abrir já nesta altura, como no celular
    await h.pronto("IMV=[{id:1,n:'Casa',p:'IE',c:'EUR',d:'2026-08-23',v:450000,N:[]}];imvForm(IMV[0],function(){})")
    await h.espera(500)
    for nome, js, alturas in (('abrir', "Q('imdT').focus()", (362, 410)), ('fechar', "document.activeElement.blur()", (756, 600, 708))):
        await h.E(GRAVA); await h.E(js); await h.espera(120)
        for a in alturas:
            await h.pg.set_viewport_size(dict(width=360, height=a)); await h.espera(35)
        await h.espera(600)
        v = await h.E("(RK=0,[...new Set(LK)])")
        assert len(v) == 1, 'ao %s o teclado o cartão ou o fundo mudou (topo/altura): %s' % (nome, v)


async def t_cartao_na_propria_camada(h):
    """O cartão fica sempre na própria camada de desenho: criar e desfazer a camada fazia ele sumir."""
    await h.pronto("IMV=[];imvForm(null,function(){})"); await h.espera(300)
    assert await h.E("getComputedStyle(document.querySelector('.gmov').firstElementChild).willChange") == 'transform', 'o cartão perdeu a camada própria'
