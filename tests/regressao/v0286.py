"""Correções da 0.2.86, confirmadas no celular."""

async def t_primeiros_passos_abrem_a_area(h):
    """Em Primeiros passos, "Primeiro lançamento" abre o Novo lançamento e "Seu plano do mês" abre Metas › Orçamento."""
    await h.pronto()
    assert await h.E("!!document.querySelector('[data-fs=entry]:not([disabled])')"), 'a linha Primeiro lançamento não está no Resumo'
    await h.pg.click('[data-fs=entry]'); await h.espera(600)
    assert await h.E("[...document.querySelectorAll('.sheet-bg')].some(x=>x.classList.contains('open'))"), 'Primeiro lançamento não abriu o Novo lançamento'
    await h.E("document.querySelectorAll('.sheet-bg.open').forEach(x=>x.classList.remove('open'));tab='resumo';render()"); await h.espera(400)
    if await h.E("!!document.querySelector('[data-fs=plan]:not([disabled])')"):
        await h.pg.click('[data-fs=plan]'); await h.espera(600)
        assert await h.E("[tab,BG.view]") == ['metas', 'orc'], 'Seu plano do mês não abriu Metas › Orçamento'


async def t_bandeiras_dentro_dos_cartoes_empilhados(h):
    """Em "Seus cartões" (pilha), a bandeira (Visa, Mastercard…) fica dentro do próprio cartão."""
    await h.pronto("KC.c=[{id:1,bk:'Co Bank',br:'m',fin:'8764',lim:5000,fc:5,vc:22,col:'#2DB34A',pm:'c',x:0,at:1},{id:2,bk:'American Express',br:'a',fin:'5046',lim:10000,fc:1,vc:25,col:'#1A1A1F',pm:'c',x:0,at:1},{id:3,bk:'Santander',br:'v',fin:'5467',lim:3000,fc:5,vc:22,col:'#7B1F2A',pm:'c',x:0,at:1}];KC.b=[];render()")
    await h.pg.click('nav [data-t=cot]'); await h.espera(400)
    await h.E("kcStack()"); await h.espera(1000)
    fora = await h.E("""[...document.querySelectorAll('#kws .kwc')].map(w=>{var c=w.querySelector('.kc-c')||w,b=w.querySelector('.kc-br');if(!b)return null;var r=c.getBoundingClientRect(),q=b.getBoundingClientRect();
      return (q.left>=r.left-1&&q.right<=r.right+1&&q.top>=r.top-1&&q.bottom<=r.bottom+1)?null:w.querySelector('.kc-bank').textContent}).filter(Boolean)""")
    assert await h.E("document.querySelectorAll('#kws .kc-br').length") >= 3, 'as bandeiras não apareceram'
    assert not fora, 'bandeira fora do cartão: %s' % fora


async def t_deslize_entre_fixos_planos_e_lista(h):
    """Em Transações › Fixos e planos, deslizar para a direita volta uma página por vez (planos → fixos → lista → aba anterior); deslize curto não muda nada."""
    await h.pronto()
    await h.pg.click('nav [data-t=lanc]'); await h.espera(400)
    await h.E("document.querySelector('#main [data-fxv=\"fx\"]').click()"); await h.espera(400)
    await h.E("document.querySelector('#main [data-fxv=\"plan\"]').click()"); await h.espera(400)
    assert await h.E("[tab,FXV]") == ['lanc', 'plan']
    await h.arrasta(60, 520, 330, 520); await h.espera(500)
    assert await h.E("[tab,FXV]") == ['lanc', 'fx'], 'planos → fixos'
    await h.arrasta(60, 520, 140, 520); await h.espera(500)
    assert await h.E("[tab,FXV]") == ['lanc', 'fx'], 'deslize curto não deveria mudar de página'
    await h.arrasta(60, 520, 330, 520); await h.espera(500)
    assert await h.E("[tab,FXV]") == ['lanc', 'lanc'], 'fixos → lista'
    await h.arrasta(60, 520, 330, 520); await h.espera(500)
    assert await h.E("tab") == 'resumo', 'lista → Resumo'
