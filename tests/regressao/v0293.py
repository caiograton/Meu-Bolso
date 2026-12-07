"""Correções da 0.2.93. AGUARDANDO confirmação no celular: os testes só valem (prefixo t_) depois que ele confirmar."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rodar import CARTAO  # noqa


async def pendente_mini_cartao_nao_passa_por_cima_da_barra(h):
    """Em Transações, ao rolar, o mini cartão e as etiquetas passam por baixo da barra das abas."""
    await h.pronto(CARTAO + "for(var i=0;i<8;i++)KC.b.push({id:10+i,c:1,d:'Transporte',cat:'Custos Fixos',sub:'Transporte',v:500,n:4,y:2026,m:10,day:3,seen:1});tab='lanc';FXV='lanc';cur={y:2026,m:11};render()")
    r = await h.E("""(()=>{var n=document.querySelector('nav').getBoundingClientRect(),m=Q('main');for(var s=0;s<4000;s+=10){m.scrollTop=s;
      for(const k of document.querySelectorAll('#main .kcmb,#main .kc-pc,#main .faest')){var q=k.getBoundingClientRect();if(q.top>n.top+4&&q.bottom<n.bottom-4){
        var e=document.elementFromPoint(q.left+q.width/2,q.top+q.height/2);return e&&e.closest('nav')?'ok':'vazou: '+k.className}}}return 'sem sobreposição'})()""")
    assert r == 'ok', r


async def pendente_etiqueta_da_parcela_nao_quebra(h):
    """A etiqueta "quitada junto · n" nunca se divide em duas linhas."""
    await h.pronto(CARTAO + "KC.b.push({id:20,c:1,d:'Transporte',cat:'Custos Fixos',sub:'Transporte',v:500,n:4,y:2026,m:10,day:3,seen:1});"
                   "var b=KC.b[0];b.pp={1:{d:'2026-12-04',g:'p1'},2:{d:'2026-12-04',g:'p1'}};b.pay=[{id:'p1',d:'2026-12-04',ks:[1,2],o:250,e:250,r:null,src:'d'}];"
                   "tab='lanc';FXV='lanc';cur={y:2026,m:11};render()")
    linhas = await h.E("[...document.querySelectorAll('#main .pqj')].map(x=>x.getClientRects().length)")
    assert linhas, 'a etiqueta não apareceu'
    assert all(n == 1 for n in linhas), 'a etiqueta quebrou em linhas: %s' % linhas
