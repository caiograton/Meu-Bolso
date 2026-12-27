"""Cartão Filtros com topo e base fixos e linha da contagem sem quebra (0.2.175)."""

BASE = ("moeda='EUR';rules.length=0;entries.length=0;for(var i=0;i<%d;i++)entries.push({id:i+1,t:'s',val:i%%90+5,cat:'Custos Fixos',sub:'Mercado',desc:'x',y:2026-i%%5,m:i%%12,day:i%%28+1});"
        "tab='resumo';render();document.querySelector('nav [data-t=lanc]').click();0")
EST = "(function(){var o=Q('bsf');if(!o)return null;var t=function(e){return Math.round(o.querySelector(e).getBoundingClientRect().top)};return[t('.gmh'),t('.save'),o.querySelector('.gmb').scrollTop]})()"


async def arrasta(h, y0, y1):
    await h.arrasta(30, y0, 30, y1, 12, False); e = await h.E(EST); await h.solta(); await h.espera(500)
    return e


async def t_cartao_filtros_nao_sobe(h):
    await h.pronto(BASE % 40 + ";setFs('1.36');0")
    await h.pg.add_style_tag(content='#bsf{bottom:260px!important}')   # tela baixa: o cartão não cabe inteiro
    await h.E("bfOpen();document.querySelector('#bsf [data-b=more]').click();0"); await h.espera(500)
    a = await h.E(EST); assert a[2] == 0
    d = await arrasta(h, 420, 200); assert d[:2] == a[:2] and d[2] > 0, 'topo ou base saíram do lugar: %s %s' % (a, d)
    d = await arrasta(h, 250, 330); f = await h.E(EST); assert d[:2] == a[:2] and f, 'fechou com o meio ainda rolado'
    await h.E("document.querySelector('#bsf .gmb').scrollTop=0;0"); await arrasta(h, 180, 560); assert await h.E("!Q('bsf')"), 'não fechou ao arrastar para baixo'


async def t_x_filtros_na_mesma_linha(h):
    for n, txt in ((1, '1 lançamento'), (2, '2 lançamentos'), (340, '340 lançamentos'), (1001, '999+ lançamentos')):
        await h.pronto(BASE % n + ";BF={q:'',a:1};render();0")
        for w, fs in ((384, 1), (320, 1.36)):
            await h.pg.set_viewport_size({'width': w, 'height': 775}); await h.E("setFs('%s');0" % fs)
            r = await h.E("(function(){var b=function(e){return document.querySelector('.bf-l '+e).getBoundingClientRect()},s=b('.bf-n span'),x=b('.lp'),f=b('.fxp');return[s.right<=x.left,x.right<=f.left,f.right<=innerWidth,Math.abs(x.top+x.height/2-f.top-f.height/2)<4]})()")
            assert all(r), (n, w, fs, r)
        assert await h.E("[].map.call(document.querySelectorAll('.bf-n i'),function(x){return x.textContent}).join(' ')") == txt
    await h.pg.click('.bf-l .lp'); assert await h.E("bfCnt(BF)") == 0
