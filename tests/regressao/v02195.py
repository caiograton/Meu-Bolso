"""Cabeçalho dos Relatórios: título no estilo dos cartões e selo sobre a onda (dados inventados)."""
from v02192 import abre

MED = """(function(){var R=function(e){var g=document.createRange();g.selectNodeContents(e);return g.getBoundingClientRect()},P=Q('rlpg'),h=R(P.querySelector('.cfh h3')),s=P.querySelector('.seal').getBoundingClientRect(),a=R(P.querySelector('.ixt')),q=R(P.querySelector('.rl-q'));
 var cruza=function(x){return x.right>s.left+4&&x.left<s.right&&x.bottom>s.top&&x.top<s.bottom-6};
 return {t:P.querySelector('.cfh h3').textContent,w:Math.round(s.width),fora:s.right>innerWidth||s.top<0,cruza:[cruza(h),cruza(a),cruza(q)]}})()"""

async def t_selo_e_titulo(h):
    await abre(h)
    for w in (320, 360, 412):
        await h.pg.set_viewport_size(dict(width=w, height=780))
        for fs in ('1', '1.12', '1.36'):
            await h.E("if(Q('rlpg'))Q('rlpg').remove();setFs('%s');rlOpen();0" % fs)
            await h.espera(350)
            r = await h.E(MED)
            assert r == dict(t='Seu dinheiroSeus relatórios', w=92, fora=False, cruza=[False] * 3), (w, fs, r)
    await h.E("Q('rlpg').querySelector('.gn-bk').click();0")
    await h.espera(500)
    assert await h.E("!Q('rlpg')")
