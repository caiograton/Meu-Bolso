"""Correção da 0.2.157, confirmada no celular: restaurar um backup com "Substituir tudo" não traz a chave de fotos
do outro celular (com ela, não dava mais para guardar comprovantes)."""


async def t_comprovante_novo_depois_de_restaurar(h):
    """Backup de outro celular restaurado: a chave de fotos dele é ignorada e uma foto nova é guardada e aberta."""
    await h.pronto("entries.push({id:1,t:'s',val:5,cat:'Custos Fixos',sub:'Saúde',desc:'Do backup',y:2026,m:11,day:1})")
    assert 'cpk' not in await h.E("(async()=>{await cpKey();return Object.keys(bkSnap())})()"), 'a chave de fotos voltou a entrar no backup'
    await h.E("(()=>{var l=bkSnap();l.cpk='cofre1:chave-de-outro-celular';entries=[];bkApply({at:new Date().toISOString(),ls:l},'all')})()")
    await h.espera(3500)
    assert await h.E("entries.length&&entries[0].desc") == 'Do backup', 'o backup não foi restaurado'
    r = await h.E("(async()=>{try{return (await cpGet(await cpPut(new Blob([new Uint8Array(9)])))).size}catch(e){return e.message}})()")
    assert r == 9, 'não deu para guardar uma foto nova depois de restaurar: %s' % r
