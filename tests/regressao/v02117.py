"""Correção da 0.2.117, confirmada no celular: "Manter como está" não muda o perfil."""


async def t_manter_como_esta_nao_salva_o_perfil(h):
    """No fim do refino do perfil, tocar em Manter como está deixa o perfil exatamente como estava (antes marcava como refinado)."""
    await h.pronto("PS.ref=0;window.PS0=JSON.stringify(PS)")
    await h.E("rfOpen()")
    await h.espera(400)
    await h.E("RF.res={name:'Focado',desc:'',msg:'',fin:{}};RF.st=99;try{rfRender()}catch(e){}")
    await h.espera(300)
    assert await h.E("!!document.querySelector('#rfov [data-rv=keep]')"), 'o botão Manter como está não apareceu'
    await h.E("document.querySelector('#rfov [data-rv=keep]').click()")
    await h.espera(300)
    assert await h.E("JSON.stringify(PS)===PS0"), 'Manter como está mudou o perfil'
