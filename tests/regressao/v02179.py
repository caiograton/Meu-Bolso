"""O teclado abre e fecha sem piscar a tela, e quando ele fecha em Trocar categoria (0.2.179)."""
from v02178 import nova

ABRE, FECHA = (463, 441, 390, 441, 463), (775, 480, 540, 610, 690, 797, 775)


async def passa(h, seq, js):
    r = [str(await h.E(js))]
    for a in seq:
        await h.pg.set_viewport_size(dict(width=384, height=a)); await h.espera(22); r.append(str(await h.E(js)))
    await h.espera(500); r.append(str(await h.E(js)))
    return sum(1 for i in range(1, len(r)) if r[i] != r[i - 1])


async def t_uma_mudanca_por_vez(h):
    await h.pg.set_viewport_size(dict(width=384, height=775)); await h.espera(300)
    J = "(function(){var r=document.querySelector('#bg .sheet').getBoundingClientRect();return[r.top,r.height,Q('app').offsetHeight,document.body.className,innerHeight]})()"
    await h.E("openSheet();0"); await h.espera(500)
    for _ in (1, 2):
        await h.E("Q('fn').focus();0"); assert await passa(h, ABRE, J) == 1, 'piscou ao abrir'
        assert await h.E("(function(){var r=Q('fn').getBoundingClientRect();return r.top>0&&r.bottom<=innerHeight})()")
        await h.E("Q('fn').blur();0"); assert await passa(h, FECHA, J) == 1, 'piscou ao fechar'


async def t_quando_o_teclado_fecha(h):
    F = "document.activeElement===Q('msni')"
    await nova(h); await h.pg.locator('#msc .tgsw [data-pk]').nth(2).tap(); assert await h.E(F), 'cor pronta não fecha o teclado'
    await h.pg.tap('#msc h3'); assert not await h.E(F), 'tocar fora do campo fecha o teclado'
    await h.E("Q('msni').focus();0"); await h.pg.touchscreen.tap(4, 200); await h.espera(100)
    assert await h.E("[!!Q('msc'),Q('msni').value]") == [True, 'Voar'] and not await h.E(F), 'tocar fora do cartão fecha só o teclado'
    await h.E("Q('msni').focus();0"); await h.pg.tap('#msc .sw.cust'); await h.espera(200); assert await h.E("isOpen('cpk')") and not await h.E(F)
    await h.E("cpClose();Q('msni').focus();0"); await h.pg.tap('#msc [data-mc=add]'); assert await h.E("!Q('msni')")


async def t_lista_desliza_sem_voltar(h):
    # vídeo do Caio de 28/12/2026: ao abrir, a lista subia e depois descia sozinha
    await nova(h, 384, 775, 775); await h.E("""window.G=[];addEventListener('resize',function(e){if(e.isTrusted)setTimeout(function(){Q('msni').scrollIntoView({block:'center'})},0)},true);
      (function f(){var n=Q('msni');if(n)G.push(Math.round(n.getBoundingClientRect().top));requestAnimationFrame(f)})();0""")
    for _ in (1, 2):
        for seq, foco in ((ABRE, 'focus'), (FECHA, 'blur')):
            await h.E("G.length=0;Q('msni').%s();0" % foco)
            for a in seq:
                await h.pg.set_viewport_size(dict(width=384, height=a)); await h.espera(22)
            await h.espera(500); g = await h.E("G"); d = {(b > a) - (b < a) for a, b in zip(g, g[1:]) if abs(a - b) > 1}
            assert len(d) == 1, 'a lista foi e voltou: %s' % g
            assert await h.E("(function(){var g=document.querySelector('#msc .gmb').getBoundingClientRect(),n=document.querySelector('#msc .nbox').getBoundingClientRect();return n.top>=g.top&&n.bottom<=g.bottom})()"), 'cores cobertas'
