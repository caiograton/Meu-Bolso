"""Correção da 0.2.170, confirmada no celular: a faculdade da Irlanda usava em 2026 a parte que não conta de anos anteriores."""


async def t_faculdade_da_irlanda_por_ano(h):
    """2026 em diante: sem os primeiros € 2.350 (integral) ou € 1.175 (meio período); até 2025, € 3.000 e € 1.500."""
    await h.pronto("PF.nac='IE';IR.on=true;IR.nat='BR';IR.sf='n';IR.d=[];IR.ie={ec:'sol',ex:[]};rules.length=0;IRC='IE'")
    for ano, meio, conta in ((2025, 0, 4000), (2025, 1, 5500), (2026, 0, 4650), (2026, 1, 5825)):
        v = await h.E("(()=>{entries.length=0;var d={k:'edu',p:'Trinity',q:0,y:'IE',nc:1};if(%d)d.m=1;entries.push({id:1,t:'s',val:7000,cat:'Conhecimento',sub:'Educação',desc:'Trinity',y:%d,m:0,day:5,dx:d});return Math.round(irYear(%d,'IE').tot*100)/100})()" % (meio, ano, ano))
        assert v == conta, 'faculdade de 7.000 em %d (%s): conta %s, esperado %s' % (ano, 'meio período' if meio else 'integral', v, conta)
