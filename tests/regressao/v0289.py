"""Correções da 0.2.89, confirmadas no celular."""

PEND = ("AUS.pend=[{id:'np1',pkg:'com.transferwise.android',fk:'fkW',f:{t:'[valor] = [valor]',x:'The exchange rate…'},"
        "x:{amt:1,cur:'EUR',desc:'',t:'s',tr:false},w:new Date(2026,10,24,8,49).getTime(),title:'1 EUR = 6.4672 BRL',"
        "text:'The exchange rate you wanted was reached at 07:20 GMT on 24 November.'}];auSave()")


async def t_data_do_corrigir_lancamento(h):
    """Em Corrigir lançamento, data incompleta ou impossível não salva e o app nunca completa nem ajusta a data sozinho."""
    await h.pronto(PEND)
    await h.E("auNpShow('np1')"); await h.espera(500)
    await h.pg.click('#aunpf'); await h.espera(500)
    await h.pg.fill('#aufxn', 'Teste')
    n0 = await h.E("entries.length")
    for data in ['31/02/2026', '12/1', '']:
        await h.pg.fill('#aufxdT', data); await h.pg.click('#aufxs'); await h.espera(500)
        assert await h.E("entries.length") == n0, 'salvou com a data "%s"' % data
        assert await h.E("AUS.pend.length") == 1, 'o aviso sumiu com a data "%s"' % data
        # desde a 0.2.167 a parte que falta aparece como "_"; os números digitados não mudam
        assert await h.E("dtDig(Q('aufxdT').value)") == data.replace('/', ''), 'o app mudou a data "%s" sozinho' % data
    await h.pg.fill('#aufxdT', '24/11/2026'); await h.pg.click('#aufxs'); await h.espera(600)
    assert await h.E("entries.length") == n0 + 1, 'com a data certa deveria salvar'
