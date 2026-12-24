"""0.2.173: Importar planilha (leitura, conferência, limite grátis, desfazer e arquivos maldosos)."""
import base64, io, zipfile
from xml.sax.saxutils import escape

NS = ' xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"'
CAB = ['Data', 'Nome', 'Valor', 'Categoria']
LINHAS = [CAB, ['05/01/2026', 'Loja', 64.2, 'Mercado'], ['09/01/2026', 'João', 40, ''], ['28/01/2026', 'Salário', 2850, '']]


def xlsx(abas, dtd='', cru=None):
    """Planilha mínima: abas = [(nome, linhas)]; cru troca o XML da primeira aba."""
    z = io.BytesIO()
    with zipfile.ZipFile(z, 'w', zipfile.ZIP_DEFLATED) as w:
        w.writestr('xl/workbook.xml', '<workbook%s><sheets>%s</sheets></workbook>' % (NS, ''.join('<sheet name="%s" sheetId="%d" r:id="r%d"/>' % (escape(n, {'"': '&quot;'}), i, i) for i, (n, _) in enumerate(abas, 1))))
        w.writestr('xl/_rels/workbook.xml.rels', '<Relationships>%s</Relationships>' % ''.join('<Relationship Id="r%d" Target="worksheets/sheet%d.xml"/>' % (i, i) for i in range(1, len(abas) + 1)))
        for i, (_, L) in enumerate(abas, 1):
            t = ''.join('<row>%s</row>' % ''.join('<c><v>%r</v></c>' % c if isinstance(c, (int, float)) else '<c t="inlineStr"><is><t>%s</t></is></c>' % (c if dtd else escape(c)) for c in l) for l in L)
            w.writestr('xl/worksheets/sheet%d.xml' % i, cru if cru and i == 1 else '<?xml version="1.0"?>%s<worksheet%s><sheetData>%s</sheetData></worksheet>' % (dtd, NS, t))
    return z.getvalue()


async def le(h, dados, nome='gastos.xlsx'):
    """Escolhe o arquivo e devolve [data, nome, tipo, valor, categoria, subcategoria], ou a mensagem de erro."""
    b = base64.b64encode(dados if isinstance(dados, bytes) else dados.encode()).decode()
    return await h.pg.evaluate("""async([n,b])=>{XP=null;var o=Q('xpg');if(o)o.remove();await xpPick(new File([Uint8Array.from(atob(b),c=>c.charCodeAt(0))],n));
      return XP?XP.L.map(r=>[r.d,r.n,r.t+(r.ok?'':'?'),r.a,r.cat,r.sub]):Q('xpmsg').textContent}""", [nome, b])


async def importa(h, dados=None):
    await le(h, dados or xlsx([('Janeiro', LINHAS)]))
    await h.E("xpGrp();xpDup();xpSave();imShow('imdone',false)")
    await h.espera(350)

LIVRE = "moeda='EUR';localStorage.setItem('plsim','free');plAfter();avCfg(10);0"


async def t_le_do_jeito_que_a_pessoa_escreve(h):
    """Título fora do topo, dia e mês sem ano, data só na primeira linha do dia, total no fim, sem título, sem data."""
    await h.pronto(LIVRE)
    r = await le(h, 'Controle da casa;;;\nDia;O que foi;Quanto;Grupo\n05/01;Loja;R$ 64,20;Mercado\n;Farmácia;18,90;Saúde\n09/01;João;R$ 1.040,00;\n28/01;Salário;2.800,00;\n;;R$ 3.923,10;\nTotal;;3.923,10;\n', 'casa 2026.csv')
    assert r == [['2026-01-05', 'Loja', 's', 64.2, 'Custos Fixos', 'Mercado'], ['2026-01-05', 'Farmácia', 's', 18.9, 'Custos Fixos', 'Saúde'], ['2026-01-09', 'João', 's?', 1040, '', ''], ['2026-01-28', 'Salário', 'e', 2800, '', 'Salário']], r
    r = await le(h, 'Date,Description,Amount\n01/13/2026,Rent,"-1,200.00"\n01/14/2026,Ana,30.00\n', 'us.csv')
    assert [x[:4] for x in r] == [['2026-01-13', 'Rent', 's', 1200], ['2026-01-14', 'Ana', 'e', 30]], r
    r = await le(h, 'Data;Nome;Receita;Despesa\n01/02/2026;Troca;10;20\n', 'x.csv')
    assert [x[2:4] for x in r] == [['e', 10], ['s', 20]], r
    r = await le(h, 'Nome;Valor\nLuz;80,10\nÁgua;30,00\nTotal;110,10\n', 'contas.csv')
    assert len(r) == 2 and await h.E("XP.need&&!!document.querySelector('#xpg .xp-mo')"), 'sem data, o app precisa perguntar o mês'
    d = await h.E("document.querySelector('#xpg [data-x=\"mo-\"]').click();XP.L[0].d")
    assert d < r[0][0], 'mudar o mês precisa mudar a data'
    assert 'lado a lado' in await le(h, 'Categoria;Jan;Fev;Mar\nMercado;400;380;420\n', 'meses.csv')


async def t_aba_de_resumo_nao_entra_em_dobro(h):
    await h.pronto(LIVRE)
    r = await le(h, xlsx([('Resumo', [['Mês', 'Entradas', 'Saídas'], ['Janeiro', 2850, 104.2]]), ('Janeiro', LINHAS)]))
    assert len(r) == 3, r
    assert 'Resumo' in await h.E("document.querySelector('#xpg .cfb').textContent"), 'a aba de fora precisa ser avisada'


async def t_lista_e_modelo_do_app_em_todas_as_linguas(h):
    """O modelo em branco baixado do app é entendido por ele mesmo, em qualquer idioma."""
    await h.pronto(LIVRE)
    r = await h.E("""(async()=>{var R=[],a=[LANG,LCODE];for(var l of ['pt','en','es','ja','de','fr','pl','it']){LANG=l;LCODE=l;R.push(l+xpTab((await xpBook(new File([await xpTpl()],'a.xlsx')))[0]).a.join(''))}LANG=a[0];LCODE=a[1];return R})()""")
    assert r == [l + 'dnvtcs' for l in ['pt', 'en', 'es', 'ja', 'de', 'fr', 'pl', 'it']], r


async def t_um_toque_muda_o_nome_inteiro_e_segurar_escolhe_varios(h):
    await h.pronto(LIVRE)
    await le(h, xlsx([('Janeiro', LINHAS + [['10/01/2026', 'João', 15, '']])]))
    await h.toca('#xpg [data-x=go2]'); await h.espera(300)
    await h.toca('#xpg [data-xg="0"] [data-xt=e]'); await h.espera(200)
    assert await h.E("XP.L.filter(r=>r.n==='João').map(r=>r.t).join('')") == 'ee'
    await h.toca('#gntst button'); await h.espera(200)
    assert await h.E("XP.L.filter(r=>r.n==='João').map(r=>r.t).join('')") == 'ss', 'Desfazer não voltou'
    c = await h.E("(r=>[r.left+40,r.top+20])(document.querySelector('#xpg [data-xg=\"0\"]').getBoundingClientRect())")
    await h.arrasta(c[0], c[1], c[0], c[1], passos=1, soltar=False); await h.espera(600); await h.solta(); await h.espera(300)
    assert await h.E("[XP.v,Object.keys(XP.S).length]") == ['sel', 1], 'segurar precisa escolher o nome'
    await h.toca('#xpg [data-xg="1"]'); await h.toca('#xpg [data-xm=e]'); await h.espera(200)
    assert await h.E("[XP.v,XP.L.filter(r=>r.t==='e').length]") == ['2', 4]
    for v in ('1', None):
        await h.E("goBack()"); await h.espera(350)
        assert await h.E("XP&&XP.v") == v, 'o voltar do celular pulou etapa'


async def t_tres_gratis_e_desfazer_devolve_ate_duas(h):
    await h.pronto(LIVRE)
    n = await h.E("entries.length")
    await importa(h)
    assert await h.E("[XPQ.n,entries.length-%d,entries[entries.length-1].desc,entries.filter(e=>e.qk).length]" % n) == [1, 3, 'Salário', 1]
    for i in range(3):
        await h.E("imUndoOpen(IMPS[IMPS.length-1].id);imUndo(false)")
        await importa(h)
    assert await h.E("[XPQ.n,XPQ.b,entries.length-%d]" % n) == [2, 2, 3], 'só 2 devoluções'
    await h.E("XPQ.n=3;window.CL=0;Q('xpfile').click=function(){CL++};Q('xppick').click()")
    assert await h.E("[!!Q('pllk'),CL]") == [True, 0], 'a quarta precisa do Plus'
    assert await le(h, xlsx([('Janeiro', LINHAS)])) == ''
    r = await h.E("(()=>{var d=JSON.parse(JSON.stringify(dataObj())),ap=o=>{try{applyData(o)}catch(e){}};XPQ={n:0,b:0};ap(d);var a=[XPQ.n,XPQ.b,IMPS[0].xl];d.xq={n:0,b:0};ap(d);return a.concat(XPQ.n)})()")
    assert r == [3, 2, 1, 3], 'o contador vai no backup e um backup antigo não zera: %s' % r
    await h.E("localStorage.setItem('plsim','');plAfter();document.querySelectorAll('#pllk').forEach(x=>x.remove());Q('xppick').click()")
    assert await h.E("CL") == 1, 'com o Plus não há limite'


async def t_repetidos_ficam_de_fora(h):
    """A mesma planilha duas vezes, e o extrato do banco depois da planilha, não duplicam."""
    await h.pronto(LIVRE)
    await importa(h)
    await le(h, xlsx([('Janeiro', LINHAS)]))
    assert await h.E("xpGrp();xpDup();XP.L.filter(r=>r.off).length") == 3
    assert await h.E("imBuild({tx:[{date:'2026-01-05',desc:'TESCO',amt:-64.2,cur:'EUR',id:''}],cur:'EUR'}).items[0].sel") is False, 'o extrato não viu o que veio da planilha'


async def t_extrato_de_banco_pede_o_plus(h):
    await h.pronto(LIVRE)
    assert 'extrato de banco' in await le(h, 'Date,Description,Amount,Balance\n13/01/2026,Rent,-1200,500\n', 'b.csv')
    assert await h.E("[!!Q('pllk'),!!document.querySelector('#cvix #pxar'),!!Q('xppick').closest('.px-blur')]") == [True, True, False]


async def t_arquivos_maldosos(h):
    """Código, entidades, bombas, valores e textos absurdos: nada roda, nada trava, nada estraga o saldo."""
    await h.pronto(LIVRE + ";window.INV=0")
    cod = ['<img src=x onerror="INV=1">', '"><svg onload=INV=1>', "'-INV=1-'", '=cmd|calc!A1', '__proto__', 'constructor', 'A' * 1000000, 'Mer\u200bca\u202edo']
    r = await le(h, xlsx([(cod[0], [CAB] + [['05/01/2026', c, 10, c] for c in cod])]))
    assert isinstance(r, list), r
    assert [x[1] for x in r][4:] == ['__proto__', 'constructor', 'A' * 120, 'Mercado'], [x[1][:30] for x in r]
    for v in ('fix', '1'):
        await h.E("xpGo('%s')" % v)
    await h.E("xpGrp();['2','sel','3'].forEach(xpGo);XP.g=0;xpGo('cat');xpDup();xpGo('4');xpGo('dup');xpSave()"); await h.espera(400)
    assert await h.E("[INV,({}).polluted===undefined,document.querySelectorAll('#app img[src=x]').length]") == [0, True, 0], 'código do arquivo entrou na tela'
    r = await le(h, 'Data;Nome;Valor\n05/01/2026;a;1e300\n05/01/2026;b;' + '9' * 40 + '\n05/01/2026;c;NaN\n30/02/2026;d;5\n05/01/2026;ok;3\n06/01/2026;ok;3\n07/01/2026;ok;3\n', 'v.csv')
    assert [x[1] for x in r if x[3] > 1e10 or x[1] in 'abc'] == [] and r[-1][1] == 'ok', r
    assert await h.E("imBuild({tx:[{date:'2026-01-05',desc:'x',amt:-1e300,id:''},{date:'2026-01-05',desc:'M\\u202ee\\u200b',amt:-1,id:''}]}).items.map(i=>i.tx.desc).join()") == 'Me', 'o extrato precisa das mesmas proteções'
    bomba = '<!DOCTYPE x [<!ENTITY a "%s">%s]>' % ('ha' * 50, ''.join('<!ENTITY %s "%s">' % (chr(98 + i), ('&%s;' % chr(97 + i)) * 10) for i in range(9)))
    await le(h, xlsx([('p', [CAB, ['05/01/2026', '&j;', 10, '']])], dtd=bomba))
    await le(h, xlsx([('p', [CAB, ['05/01/2026', '&e;', 10, '']])], dtd='<!DOCTYPE x [<!ENTITY e SYSTEM "file:///etc/hosts">]>'))
    assert 'localhost' not in str(await h.E("XP&&XP.L.map(r=>r.n).join()"))
    assert 'ler este arquivo' in await le(h, xlsx([('p', LINHAS)], cru='<a>' + ' ' * 45000000)), 'arquivo que cresce demais precisa parar'
    assert '50 mil' in await le(h, 'Nome;Valor\n' + 'a;1\n' * 50001, 'g.csv')
    assert 'ler este arquivo' in await le(h, xlsx([('p', LINHAS + [['30/01/2026', 'x\u0007', 1, '']])])), 'arquivo estragado no meio não pode entrar pela metade'
    for lixo in (b'PK\x03\x04' + b'\x00' * 40, b'MZ\x90\x00' * 50, b'', b'\xd0\xcf\x11\xe0' * 9, 'Nome;Valor\n"aberta;1\n'):
        assert isinstance(await le(h, lixo), str), 'lixo lido como planilha'
    assert await h.E("[INV,IMBUSY,isFinite(nf?1:0)]") == [0, False, True]
