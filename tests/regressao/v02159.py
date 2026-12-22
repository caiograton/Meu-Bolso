"""Correção da 0.2.159, confirmada no celular: o voltar do Android fecha só a tela que está na frente
(antes fechava o lançamento por trás de Ver comprovante e a página por trás das janelas de Backups)."""

FOTO = "(async()=>{var i=await cpPut(new Blob([new Uint8Array(9)]));openSheet();setType('s');Q('fv').value='79,99';DXF.c=i})()"


async def t_voltar_fecha_so_o_comprovante(h):
    """Ver e ajustar o comprovante com um lançamento sendo preenchido: o voltar fecha a foto e o lançamento fica."""
    await h.pronto()
    await h.E(FOTO)
    for abre, aberta in (("cpView(DXF.c,null)", "!!Q('cpv')"), ("Q('cpe').classList.add('open')", "isOpen('cpe')")):
        await h.E("(()=>{%s})()" % abre)
        await h.espera(300)
        assert await h.E(aberta), 'a tela não abriu: ' + abre
        await h.E("goBack()")
        await h.espera(400)
        r = await h.E("[%s,isOpen('bg'),Q('fv').value]" % aberta)
        assert r == [False, True, '79,99'], 'o voltar não fechou só a foto (%s): %s' % (abre, r)


async def t_voltar_nas_janelas_de_backups(h):
    """Janela por cima da página Backups: o voltar fecha a janela e a página fica."""
    await h.pronto("bkPage()")
    for abre, id in (("bkPw('make')", 'bkpw'), ("andTog()", 'gqdlg')):
        await h.E("(()=>{%s})()" % abre)
        await h.espera(500)
        assert await h.E("!!Q('%s')" % id), 'a janela não abriu: ' + abre
        await h.E("goBack()")
        await h.espera(400)
        assert await h.E("[!!Q('%s'),!!Q('bkpg')]" % id) == [False, True], 'o voltar não fechou só a janela: ' + abre
