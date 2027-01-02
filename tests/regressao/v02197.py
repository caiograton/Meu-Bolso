"""Tela de carregamento ao importar um extrato em outra moeda e arrastar entre Mês, Ano e Período (dados inventados)."""
from v02192 import abre

# do toque em Importar até a tela abrir, e se ela fica por cima de tudo
MEDE = """new Promise(function(fim){var t0=performance.now(),ap=null,cima=null;Q('imok').click();(function f(){var t=performance.now()-t0,a=Q('dlp').classList.contains('open')&&!DL.done;
 if(a&&ap===null)ap=t;if(a&&t-ap>60&&cima===null){var r=Q('dlc').getBoundingClientRect(),e=document.elementFromPoint(r.left+r.width/2,r.top+r.height/2);cima=!!(e&&e.closest('#dlp'))}
 if(cima!==null&&!a||t>6000){fim([ap===null?-1:Math.round(ap),cima,Q('dlp').classList.contains('open')&&!DL.done]);return}requestAnimationFrame(f)})()})"""


async def t_extrato_em_outra_moeda_abre_o_carregamento(h):
    await h.pronto()
    await h.E("imRate=function(){return new Promise(function(r){setTimeout(function(){r(1.5)},900)})};0")
    await h.E("imPick(new File(['Data;Descricao;Valor;Saldo\\n02/12/2024;Tesco;-20,00;80,00\\n03/12/2024;Maria;-10,00;70,00\\n04/12/2024;Luas;-5,00;65,00\\n'],'b.csv'));0")
    await h.espera(1600)
    await h.E("imResp('c',moeda==='EUR'?'USD':'EUR');0"); await h.espera(100)
    ap, cima, presa = await h.E(MEDE)
    assert 0 <= ap < 300, 'a tela de carregamento não abriu no toque: %s ms' % ap
    assert cima, 'a tela de carregamento ficou atrás de outra janela'
    assert not presa, 'a tela de carregamento não fechou'


async def t_arrastar_entre_as_abas_dos_relatorios(h):
    await abre(h); await h.E("rlOpen();0"); await h.espera(600)
    aba = "[RL.q,!!document.querySelector('#rlpg.on')]"
    qs = [(await h.E(aba))[0]]
    for _ in range(2):
        await h.arrasta(330, 430, 120, 430); await h.espera(500); qs.append((await h.E(aba))[0])
    assert len(set(qs)) == 3, 'arrastar não passou por Mês, Ano e Período: %s' % qs
    await h.arrasta(330, 430, 120, 430); await h.espera(500)
    assert await h.E(aba) == [qs[2], True], 'depois da última aba não deve sair'
    for q in (qs[1], qs[0]):
        await h.arrasta(80, 430, 300, 430); await h.espera(500)
        assert await h.E(aba) == [q, True], 'não voltou para a aba anterior'
