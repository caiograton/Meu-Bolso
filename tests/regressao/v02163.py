"""Correção da 0.2.163, confirmada no celular: no tema escuro, o país escolhido e as setas do ano
nos Impostos do ano ficavam quase da cor do fundo."""

DADOS = "PF.nac='IE';IR.on=true;IR.nat='BR';IR.sf='n';IR.d=[];IR.ie={ec:'sol',ex:[]};render();"
CONTRASTE = """(s)=>{var c=v=>{v=v.map(x=>{x/=255;return x<=.03928?x/12.92:Math.pow((x+.055)/1.055,2.4)});return .2126*v[0]+.7152*v[1]+.0722*v[2]},
 rgb=t=>t.match(/[\\d.]+/g).map(Number).slice(0,3),a=c(rgb(getComputedStyle(document.querySelector(s)).color)),b=c(rgb(getComputedStyle(document.body).getPropertyValue('--bg')?getComputedStyle(document.querySelector('#app')).backgroundColor:'0,0,0'));
 return (Math.max(a,b)+.05)/(Math.min(a,b)+.05)}"""


async def t_pais_e_setas_legiveis_no_escuro(h):
    """O país escolhido e a seta do ano têm contraste de texto legível (4,5) nos dois temas."""
    await h.pronto(DADOS)
    for tema in ('dark', 'light'):
        await h.E("document.documentElement.setAttribute('data-theme','%s')" % tema)
        await h.espera(300)
        for s in ('#main .ixt > button.on', '#main .iyr button[data-iry="1"]'):
            r = await h.pg.evaluate(CONTRASTE, s)
            assert r >= 4.5, '%s no tema %s: contraste %.1f' % (s, tema, r)
