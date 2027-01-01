"""Correções da 0.2.166, confirmadas no celular: o aviso de download aparecia atrás do comprovante aberto
e "Marcado como pedido" aparecia atrás do cartão."""

FRENTE = ("(q=>{var e=document.querySelector(q);if(!e)return 'sem aviso';e.style.pointerEvents='auto';var r=e.getBoundingClientRect(),"
          "x=document.elementFromPoint(r.left+r.width/2,r.top+r.height/2);e.style.pointerEvents='';return e.contains(x)?'':'atrás de '+(x&&(x.id||x.className))})('%s')")


async def t_aviso_de_download_na_frente_do_comprovante(h):
    """Baixar um comprovante mostra o aviso na frente do comprovante, logo acima do botão."""
    await h.pronto()
    await h.E("(async()=>{exFileSave=()=>true;window.Capacitor={Plugins:{FileSave:{save:async()=>({})}}};var c=document.createElement('canvas');c.width=300;c.height=400;"
              "c.getContext('2d').fillRect(0,0,300,400);var b=await new Promise(r=>c.toBlob(r,'image/jpeg'));"
              "cpView(await cpPut(b),{t:'s',val:9,cat:'Alimentação',sub:'Mercado',desc:'Teste',y:2026,m:0,day:1,dx:{}})})()")
    await h.espera(1300)
    await h.E("[...document.querySelectorAll('#cpv button')].find(b=>/Baixar/.test(b.textContent)).click()")
    await h.espera(1300)
    r = await h.E("(()=>{var e=[...document.querySelectorAll('#app *,body>*')].filter(x=>x.children.length<2&&/Cópia salva em/.test(x.textContent)&&!x.closest('script')).pop();if(!e)return null;e.id='avteste';return e.getBoundingClientRect().bottom<=document.querySelector('#cpv .cpva').getBoundingClientRect().top+2})()")
    assert r is not None, 'o aviso não apareceu'
    assert r, 'o aviso não está acima dos botões'
    f = await h.E(FRENTE % '#avteste')
    assert f == '', 'aviso ' + f


async def t_marcado_como_pedido_na_frente_do_cartao(h):
    """O aviso rápido fica na frente do cartão Trabalho em casa ao marcar o pedido."""
    await h.pronto("PF.nac='IE';IR.on=true;IR.nat='BR';IR.sf='n';IR.d=[];IR.ie={ec:'sol',ex:['casa']};IR.wd={};rules.length=0;entries.length=0;"
                   "entries.push({id:1,t:'s',val:900,cat:'Custos Fixos',sub:'Contas',desc:'Luz',y:new Date().getFullYear(),m:0,day:1});IRC='IE';render();")
    await h.E("irWf()")
    await h.espera(400)
    await h.E("(()=>{var i=Q('irwd');i.value='100';i.dispatchEvent(new Event('input',{bubbles:true}))})()")
    await h.espera(200)
    await h.E("document.querySelector('#irwf [data-wa=\"1\"]').click()")
    await h.espera(400)
    assert 'Marcado como pedido' in await h.E("Q('gntst')?Q('gntst').textContent:''"), 'o aviso não apareceu'
    assert await h.E("!!Q('irwf')"), 'o cartão fechou'
    # o toast fica embaixo: basta estar em uma camada acima da do cartão
    f = await h.E(FRENTE % '#gntst')
    assert f == '', 'aviso ' + f
