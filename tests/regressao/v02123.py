"""Correção da 0.2.123, confirmada no celular: ir de Entrada para Saída não dá um pulo."""


async def t_entrada_para_saida_sem_pulo(h):
    """Do primeiro quadro em diante, o cartão já fica na altura certa ao trocar para a Saída."""
    await h.pronto()
    await h.E("Q('fab').click()")
    await h.espera(800)
    await h.E("setType('e')")
    await h.espera(400)
    a = await h.E("(async()=>{var sh=document.querySelector('#bg .sheet'),H=[];setType('s');for(var i=0;i<5;i++){H.push(sh.getBoundingClientRect().height);await new Promise(r=>requestAnimationFrame(r))}return H})()")
    assert len(set(a)) == 1, 'a altura mudou depois da troca (pulo): %s' % a
