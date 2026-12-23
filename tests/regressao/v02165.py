"""Correções da 0.2.165, confirmadas no celular: "Não tenho comprovante" aparecia ao anexar nas contas da casa
e a resposta da ajuda sobre lançamentos automáticos nos impostos ficava em português nos outros idiomas."""

DADOS = ("PF.nac='IE';IR.on=true;IR.nat='BR';IR.sf='n';IR.d=[];IR.ie={ec:'sol',ex:['casa']};rules.length=0;entries.length=0;var Y=new Date().getFullYear();"
         "entries.push({id:1,t:'s',val:90,cat:'Custos Fixos',sub:'Contas',desc:'Internet',y:Y,m:0,day:1},"
         "{id:2,t:'s',val:70,cat:'Custos Fixos',sub:'Saúde',desc:'Consulta',y:Y,m:0,day:1,dx:{k:'saude',p:'GP',q:0,y:'IE'}});"
         "rules.push({id:3,t:'s',val:150,cat:'Custos Fixos',sub:'Contas',desc:'Luz',start:Y*12,day:1});IRC='IE';render();")


async def t_conta_da_casa_sem_nao_tenho_comprovante(h):
    """Contas da casa (avulsa e fixa) não oferecem "Não tenho comprovante"; o gasto dedutível continua oferecendo."""
    await h.pronto(DADOS)
    for tipo, nome, tem in (('casa', 'Internet', False), ('casa', 'Luz', False), ('saude', 'Consulta', True)):
        await h.E("irLs('%s',new Date().getFullYear())" % tipo)
        await h.espera(200)
        await h.E("document.querySelector('.ixg[data-i=\"'+irLsR().findIndex(r=>r.s.desc==='%s')+'\"] [data-xa]').click()" % nome)
        await h.espera(200)
        assert await h.E("!!Q('cpov')"), 'não abriu Anexar em ' + nome
        assert await h.E("!!Q('cpov').querySelector('.cpno')") == tem, 'Não tenho comprovante errado em ' + nome
        await h.E("Q('cpov').remove();Q('ixl').remove()")


async def t_ajuda_de_impostos_traduzida(h):
    """Toda pergunta e resposta da área de impostos da ajuda tem tradução."""
    falta = await h.E("HELP.filter(a=>JSON.stringify(a.q||'').indexOf('Como marco um gasto como dedutível?')>=0).flatMap(a=>a.q.flatMap(q=>[q[0],q[1]])).filter(t=>TT(t)===t).map(t=>t.slice(0,60))")
    assert falta == [], 'sem tradução: %s' % falta
    assert await h.E("HELP.some(a=>JSON.stringify(a.q||'').indexOf('Como marco um gasto como dedutível?')>=0)"), 'não achou a área de impostos'
t_ajuda_de_impostos_traduzida.lingua = 'en-US'
