"""Correção da 0.2.172, confirmada no celular: ao baixar pela pré-visualização, a janela do download ficava escondida atrás dela."""

NATIVO = ("window.Capacitor={isNativePlatform:function(){return true},isPluginAvailable:function(n){return n==='FileSave'},Plugins:{FileSave:{check:async function(){return{ok:false}},"
          "save:async function(o){await new Promise(function(r){setTimeout(r,400)});return{uri:'content://media/external/downloads/1',open:true,name:o.name,size:9}}}}};")
VE = "(()=>{var r=Q('dlc').getBoundingClientRect(),e=document.elementFromPoint(r.left+r.width/2,r.top+r.height/2);return [!!(e&&e.closest('#dlp')),Q('dlh')?Q('dlh').textContent:Q('dlc').querySelector('.dlh').textContent]})()"


async def t_download_na_frente_da_previsualizacao(h):
    """Salvando e Documento salvo aparecem por cima da pré-visualização, na planilha e no PDF do imóvel."""
    await h.pronto("entries.length=0;entries.push({id:1,t:'s',val:10,cat:'Conforto',sub:'Casa',desc:'Loja',y:2026,m:0,day:5});render();" + NATIVO)
    for nome, abre in (('lista', "exOpen();exSetRange(new Date(2026,0,1),new Date(2026,0,31));exFm('lista')"), ('imóvel', "IVX={im:'Casa',blob:new Blob(['x'],{type:'application/pdf'}),pages:1,imgs:null};exView(IVX);0")):
        await h.E(abre)
        if nome == 'lista':
            await h.E("Q('exgo').onclick()"); await h.espera(300); await h.E("Q('exview').click()")
        await h.espera(200)
        await h.E("Q('exvp').click()"); await h.espera(200)
        assert await h.E(VE) == [True, 'Salvando em Downloads…'], nome + ': o andamento ficou atrás'
        await h.espera(600)
        assert await h.E(VE) == [True, 'Documento salvo'], nome + ': a confirmação ficou atrás'
        await h.E("dlHide();Q('exv').hidden=true")
