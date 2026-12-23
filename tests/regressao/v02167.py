"""Correções da 0.2.167, confirmadas no celular: Configurações abriam no final da página, o campo de data aceitava
dia e mês impossíveis e apagar um número na data pela metade embaralhava os outros."""


async def t_configuracoes_abrem_no_topo(h):
    """Rolar as Configurações até o fim, sair e entrar de novo: abre no topo."""
    await h.pronto()
    for _ in range(2):
        await h.E("Q('cfg').click()"); await h.espera(1200)
        assert await h.E("Q('cfb').scrollTop") == 0, 'as Configurações não abriram no topo'
        await h.E("Q('cfb').scrollTop=9999"); await h.espera(100)
        assert await h.E("Q('cfb').scrollTop") > 100, 'a página não rolou'
        await h.E("Q('cbg').classList.remove('open')"); await h.espera(300)


async def digita(h, texto):
    await h.E("(()=>{var e=Q('fdt');e.value='';e._dto='';e._dtf=false;e.focus()})()")
    await h.pg.keyboard.type(texto)
    return await h.E("Q('fdt').value")


async def t_data_nao_aceita_dia_e_mes_impossiveis(h):
    """O número que não encaixa em dia ou mês não entra; o ano é livre."""
    await h.pronto("openSheetNew()"); await h.espera(400)
    for texto, fica in (('9', ''), ('32', '3'), ('00', '0'), ('1513', '15/1'), ('3102', '31/0'),
                        ('29022024', '29/02/2024'), ('15120001', '15/12/0001'), ('15129999', '15/12/9999')):
        v = await digita(h, texto)
        assert v == fica, 'digitar %s deu "%s", esperado "%s"' % (texto, v, fica)


async def t_apagar_numero_na_data_pela_metade(h):
    """Apagar um número no meio de uma data ainda incompleta mantém os outros no lugar."""
    await h.pronto("openSheetNew()"); await h.espera(400)
    await digita(h, '151220')
    await h.E("Q('fdt').setSelectionRange(2,2)"); await h.pg.keyboard.press('Backspace')
    v = await h.E("Q('fdt').value"); assert v == '1_/12/20__', 'os números saíram do lugar: ' + v
    await h.pg.keyboard.type('1')
    v = await h.E("Q('fdt').value"); assert v == '11/12/20__', 'o número novo não entrou no lugar: ' + v
