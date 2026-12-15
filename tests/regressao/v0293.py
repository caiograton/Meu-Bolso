"""Correções da 0.2.93, confirmadas no celular (na 0.2.94)."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rodar import CARTAO  # noqa


async def t_mini_cartao_nao_passa_por_cima_da_barra(h):
    """Em Transações, ao rolar, o mini cartão e as etiquetas passam por baixo da barra das abas."""
    await h.pronto(CARTAO + "for(var i=0;i<8;i++)KC.b.push({id:10+i,c:1,d:'Transporte',cat:'Custos Fixos',sub:'Transporte',v:500,n:4,y:2026,m:10,day:3,seen:1});tab='lanc';FXV='lanc';cur={y:2026,m:11};render()")
    r = await h.E("""(()=>{var n=document.querySelector('nav').getBoundingClientRect(),m=Q('main');for(var s=0;s<4000;s+=10){m.scrollTop=s;
      for(const k of document.querySelectorAll('#main .kcmb,#main .kc-pc,#main .faest')){var q=k.getBoundingClientRect();if(q.top>n.top+4&&q.bottom<n.bottom-4){
        var e=document.elementFromPoint(q.left+q.width/2,q.top+q.height/2);return e&&e.closest('nav')?'ok':'vazou: '+k.className}}}return 'sem sobreposição'})()""")
    assert r == 'ok', r


async def t_etiqueta_da_parcela_nao_quebra(h):
    """A linha do mini cartão com a parcela (ex.: "2x4") nunca se divide em duas linhas.
    Desde a 0.2.143 a etiqueta "quitada junto" saiu da lista; a parcela fica embaixo do valor."""
    await h.pronto(CARTAO + "KC.b.push({id:20,c:1,d:'Transporte',cat:'Custos Fixos',sub:'Transporte',v:500,n:4,y:2026,m:10,day:3,seen:1});"
                   "tab='lanc';FXV='lanc';cur={y:2026,m:11};render()")
    alt = await h.E("[...document.querySelectorAll('#main .item .v2')].map(x=>{var r=[...x.children].map(c=>c.getBoundingClientRect().top);return Math.max(...r)-Math.min(...r)})")
    assert alt, 'a parcela não apareceu'
    assert all(d < 6 for d in alt), 'a linha da parcela quebrou: %s' % alt
