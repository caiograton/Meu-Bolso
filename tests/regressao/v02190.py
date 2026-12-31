"""Entradas e Saídas sem vazar, "Tem certeza?" no cartão central e voltar do Android nas perguntas da importação (dados inventados)."""
from v02171 import DADOS

CABE = """(function(q){var R=[];document.querySelectorAll(q).forEach(function(r){if(!r.offsetWidth)return;var L=r.getBoundingClientRect(),P=r.parentElement.getBoundingClientRect();
 r.querySelectorAll('small,b').forEach(function(e){var g=document.createRange();g.selectNodeContents(e);var x=g.getBoundingClientRect();if(x.right>Math.min(L.right,P.right)+.5||x.left<L.left-.5)R.push(e.textContent)})});return R})"""
CSV = "Date,Description,Amount (EUR),Balance\\n05/12/2026,Payment,100.00,134.50\\n10/12/2026,Rent,-30.00,104.50\\n"
ABRE = "imPick(new File(['" + CSV + "'],'x.csv')).then(function(){return !!IM})"

async def t_entradas_e_saidas_nao_vazam(h):
    """Extrato e Resumo: do valor comum ao absurdo, nada passa da borda, nem o Saldo do mês."""
    await h.pg.set_viewport_size(dict(width=360, height=780))
    await h.pronto(DADOS)
    assert await h.E(ABRE)
    for fs in ('1', '1.12', '1.36'):
        for v in (12275.76, 112245.76, 1234567.89, 9999999999999.99):
            r = await h.E("(function(){setFs('%s');IM.items[0].tx.amt=%s;IM.items[1].tx.amt=-%s;imRender();return %s('#imb .row2')})()" % (fs, v, v, CABE))
            assert r == [], (fs, v, r)
    await h.E("imClose();0")
    for v in (12275.76, 112245.76, 9999999999999.99):
        await h.E("entries=['e','e','s'].map(function(t){return{id:nid++,t:t,val:%s,cat:'',sub:'',desc:'x',y:new Date().getFullYear(),m:new Date().getMonth(),day:1}});tab='resumo';render();0" % v)
        await h.espera(80)
        r = await h.E(CABE + "('#main .row2')")
        s = await h.E("(function(){var g=document.createRange();g.selectNodeContents(Q('saldo'));return g.getBoundingClientRect().right<=innerWidth})()")
        assert r == [] and s, (v, r, s)

async def t_tem_certeza_no_cartao_central(h):
    await h.pronto(DADOS)
    r = await h.E("(function(){hpCf('extrato','');var o=Q('hpcf'),c=o.querySelector('.gmc'),r=[!!c.querySelector('.gmh .gmey'),!!c.querySelector('.obwv'),c.querySelector('h3 em').textContent,!!o.querySelector('.dlg')];Q('hpcfy').click();return r.concat(!!Q('hpcf'))})()")
    assert r == [True, True, 'certeza?', False, False], r

async def t_voltar_fecha_so_a_pergunta_da_importacao(h):
    await h.pronto(DADOS)
    assert await h.E(ABRE)
    r = await h.E("(function(){imRvAsk('Trazer esta linha de volta?','x','Trazer de volta','Manter fora',function(){});var a=!!Q('rvask');goBack();return [a,!!Q('rvask'),isOpen('imbg')]})()")
    assert r == [True, False, True], r
