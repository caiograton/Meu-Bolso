"""Correções da 0.2.135, confirmadas no celular: a barra "‹ 1 de N ›" só em Completar lançamento, e "Remover foto" só com foto no perfil."""

ENTRADAS = ("var n=new Date();function M(o){var e=Object.assign({id:nid++,t:'s',cat:'',sub:'',desc:'',val:5,goal:'',cc:null,rate:1,"
            "y:n.getFullYear(),m:n.getMonth(),day:n.getDate()},o);entries.push(e);return e.id}"
            "window.IDQ=M({qk:1,tm:'18:52'});window.IDN=M({cat:'Prazeres',sub:'Restaurante',desc:'Almoço'});render()")


async def t_barra_1_de_n_so_ao_completar(h):
    """Editar pela aba Transações (e criar um lançamento) não mostra "‹ 1 de N ›"; completar um lançamento rápido mostra."""
    await h.pronto(ENTRADAS)
    vis = "getComputedStyle(Q('qknav')).display!=='none'"
    assert await h.E("openSheet(IDQ)," + vis), 'a barra não aparece ao completar o lançamento rápido'
    await h.E("closeSheet()")
    await h.espera(300)
    assert not await h.E("openSheet(IDN)," + vis), 'a barra "1 de N" aparece ao editar uma transação comum'
    await h.E("closeSheet()")
    await h.espera(300)
    assert not await h.E("openSheet()," + vis), 'a barra "1 de N" aparece no novo lançamento'


async def t_remover_foto_so_com_foto(h):
    """Sem foto no perfil, o botão "Remover foto" fica escondido de verdade (um estilo o deixava visível)."""
    await h.pronto()
    r = await h.E("[Q('phrm').hidden,getComputedStyle(Q('phrm')).display]")
    assert r[0] and r[1] == 'none', '"Remover foto" aparece sem foto: %s' % r
