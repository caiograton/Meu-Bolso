"""Leitores dentro do app: leitor de colunas, Bradesco, conta do Nubank e Revolut (dados inventados)."""
from v02171 import DADOS

LINHAS = "(function(P){return P.map(function(p){return p.map(function(r,i){var a=r.map(function(c){return {x:c[0],w:c[2]||30,s:c[1],y:800-i*14}});return {y:800-i*14,a:a,t:a.map(function(x){return x.s}).join('   ')}})})})"

async def t_leitor_de_colunas_funciona_dentro_do_app(h):
    await h.pronto(DADOS)
    r = await h.E("(function(){var P=" + LINHAS + "([[[[78,'Data'],[226,'Descrição'],[383,'Débito'],[442,'Crédito'],[521,'Saldo']],[[43,'02 OUT 2026',72],[146,'MERCADO TESTE',90],[384,'50,00'],[517,'950,00']],[[43,'03 OUT 2026',72],[146,'CLIENTE TESTE',90],[447,'100,00'],[517,'1.050,00']],[[43,'04 OUT 2026',72],[146,'PADARIA TESTE',90],[384,'20,00'],[517,'1.030,00']]]]);return imColPdf(P).map(function(x){return [x.date,x.amt]})})()")
    assert r == [['2026-10-02', -50], ['2026-10-03', 100], ['2026-10-04', -20]], r

async def t_revolut_data_americana(h):
    await h.pronto(DADOS)
    r = await h.E("(function(){var P=" + LINHAS + "([[[[40,'Date'],[120,'Description'],[330,'Money out'],[420,'Money in'],[500,'Balance']],[[40,'Nov 3, 2026'],[120,'Lidl'],[335,'€38.40'],[490,'€961.60']],[[40,'Nov 5, 2026'],[120,'Transfer from Ana'],[420,'€20.00'],[490,'€981.60']]]]);return imRevolut(P).map(function(x){return [x.date,x.amt]})})()")
    assert r == [['2026-11-03', -38.4], ['2026-11-05', 20]], r
