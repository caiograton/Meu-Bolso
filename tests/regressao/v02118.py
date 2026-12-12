"""Correções da 0.2.118, confirmadas no celular: deslizar Saída/Entrada, entrar arrastando nas Configurações (sem pulo,
também em Sobre e termos e Central de ajuda) e Conectividade sem travar depois de fechar arrastando."""


async def _cfg_row(h, txt, raiz='#cfb'):
    return await h.E("(()=>{var t=%r,L=[...document.querySelectorAll('%s .cfgrow')].concat([...document.querySelectorAll('%s button')]);"
                     "var e=L.find(x=>x.offsetParent&&x.textContent.trim().indexOf(t)===0);"
                     "if(!e)return null;e.scrollIntoView({block:'center'});var q=e.getBoundingClientRect();return [q.left+q.width*.75,q.top+q.height/2]})()" % (txt, raiz, raiz))


async def t_deslizar_troca_saida_e_entrada(h):
    """Deslizar o cartão do Novo lançamento para a esquerda vai para a Entrada; para a direita, volta para a Saída."""
    await h.pronto()
    await h.E("Q('fab').click()")
    await h.espera(800)
    assert await h.E("type") == 's'
    await h.arrasta(320, 560, 120, 560, passos=10)
    await h.espera(600)
    assert await h.E("type") == 'e', 'deslizar para a esquerda não foi para a Entrada'
    await h.arrasta(120, 560, 320, 560, passos=10)
    await h.espera(600)
    assert await h.E("type") == 's', 'deslizar para a direita não voltou para a Saída'


async def t_configuracoes_entrar_arrastando_sem_pulo(h):
    """Arrastar a linha Perfil e privacidade para a esquerda entra na página, e o título fica no mesmo lugar (sem pulo da onda)."""
    await h.pronto()
    await h.toca('#cfg')
    await h.espera(800)
    t0 = await h.E("Math.round(Q('ctitle').getBoundingClientRect().top)")
    r = await _cfg_row(h, 'Perfil e privacidade')
    await h.espera(200)
    await h.arrasta(r[0], r[1], r[0] - 240, r[1], passos=12)
    await h.espera(600)
    assert await h.E("CFGV") == 11, 'não entrou em Perfil e privacidade arrastando'
    t1 = await h.E("Math.round(Q('ctitle').getBoundingClientRect().top)")
    assert t0 == t1, 'o título pulou (%s → %s)' % (t0, t1)


async def t_entrar_arrastando_em_sobre_e_ajuda(h):
    """Sobre e termos e Central de ajuda também abrem arrastando a linha para a esquerda."""
    await h.pronto()
    await h.toca('#cfg')
    await h.espera(800)
    for nome in ('Sobre e termos', 'Central de ajuda'):
        n0 = await h.E("CFGV+'|'+[...document.querySelectorAll('.gn-full')].filter(x=>!x._c).length")
        r = await _cfg_row(h, nome)
        assert r, 'não achei a linha ' + nome
        await h.espera(200)
        await h.arrasta(r[0], r[1], r[0] - 240, r[1], passos=12)
        await h.espera(700)
        n1 = await h.E("CFGV+'|'+[...document.querySelectorAll('.gn-full')].filter(x=>!x._c).length")
        assert n1 != n0, nome + ' não abriu arrastando'
        for _ in range(2):
            if await h.E("CFGV+'|'+[...document.querySelectorAll('.gn-full')].filter(x=>!x._c).length") == n0:
                break
            await h.arrasta(140, 46, 400, 46, passos=10)
            await h.espera(700)


async def t_conectividade_fechar_arrastando_libera(h):
    """Fechar a página da troca (Receber/Trocar) arrastando para a direita faz a mesma limpeza do botão voltar; sem isso, os botões ficavam travados."""
    await h.pronto()
    await h.E("window.FECHOU=0;var o=cxPage('cxp-host','Mostre este QR','<div style=\"height:300px\"></div>','');o._onclose=function(){FECHOU++}")
    await h.espera(700)
    await h.arrasta(60, 500, 330, 500, passos=12)
    await h.espera(700)
    assert not await h.E("!!document.querySelector('#cxp-host.on')"), 'a página não fechou arrastando'
    assert await h.E("FECHOU") >= 1, 'fechar arrastando não fez a limpeza (_onclose)'
