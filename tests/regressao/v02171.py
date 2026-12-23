"""0.2.171: Excel e lista (CSV) em Gerar extrato, e a etiqueta do Plus em tudo o que é do Plus."""
import base64, io, re, zipfile

DADOS = ("entries.length=0;[[2,'s',1300,'Custos Fixos','Aluguel','Aluguel'],[5,'s',64.2,'Custos Fixos','Mercado','=HYPERLINK(\"http://x\",\"a\")'],"
         "[15,'e',2850,'','Salário','<b>João</b> & \"cia\"; fim']].forEach(function(x,i){entries.push({id:i+1,t:x[1],val:x[2],cat:x[3],sub:x[4],desc:x[5],y:2026,m:0,day:x[0]})});render();")
GERA = "exOpen();exSetRange(new Date(2026,0,1),new Date(2026,0,31));exFm('%s')"


async def gera(h, f):
    await h.E(GERA % f)
    await h.E("Q('exgo').onclick()")
    await h.espera(400)
    return base64.b64decode(await h.E("exB64(EX.blob)"))


async def t_excel_valido_e_sem_formula_de_fora(h):
    """O arquivo abre inteiro, os totais batem e um nome que começa com = sai como texto."""
    await h.pronto(DADOS)
    z = zipfile.ZipFile(io.BytesIO(await gera(h, 'xlsx')))
    assert z.testzip() is None, 'zip com erro'
    jan = z.read('xl/worksheets/sheet2.xml').decode()
    assert re.findall(r'<f>(.*?)</f>', jan) == ['SUMIF(F5:F7,&quot;&gt;0&quot;)', 'SUMIF(F5:F7,&quot;&lt;0&quot;)', 'B2+D2'], 'fórmula inesperada: %s' % re.findall(r'<f>(.*?)</f>', jan)
    assert '<v>2850</v>' in jan and '<v>-1364.2</v>' in jan and '<v>1485.8</v>' in jan, 'totais errados'
    assert '=HYPERLINK(' in jan and '&lt;b&gt;João' in jan, 'texto não saiu como texto'


async def t_lista_csv_separador_e_formula(h):
    """Em português: ponto e vírgula, vírgula decimal, e o texto que parece fórmula sai com apóstrofo."""
    await h.pronto(DADOS)
    L = (await gera(h, 'csv')).decode('utf-8-sig').split('\r\n')
    assert L[1].startswith('02/01/2026;Aluguel;Saída;Custos Fixos;Aluguel;-1300,00;EUR;Não'), L[1]
    assert ';"\'=HYPERLINK(""http://x"",""a"")";' in L[2], L[2]
    assert ';"<b>João</b> & ""cia""; fim";Entrada;' in L[3], L[3]


async def t_etiqueta_em_tudo_que_e_do_plus(h):
    """No grátis, cada função do Plus mostra a etiqueta; com o Plus, nenhuma aparece. Função nova em PLK precisa entrar aqui."""
    onde = {'au': "#clist [data-cv='14'] .px-chip", 'imp': "#clist [data-cv='10'] .px-chip", 'pdf': "#exfm [data-ef=pdf] .px-chip", 'xls': "#exfm [data-ef=xlsx] .px-chip",
            'send': "#cv5 [data-cxm] .px-chip", 'rate': ".swrw:has(#aron) .px-chip", 'voz': "#qkm .px-chip", 'ir': "#irpdf .px-chip", 'goal': "[data-newg] .px-chip", 'gedit': ".goal .gh .px-chip", 'imv': "#exvpl:not([hidden]) .px-chip"}
    await h.pronto(DADOS + "localStorage.setItem('vcsup','1');vcAvail=function(){return true};GQ.n=1;GQ.fix='e';goals=[{id:1,fr:1,name:'Viagem',target:2000,s0:300,deadline:'2099-06-30'}];PF.nac='IE';IR.on=true;IR.nat='BR'")
    chaves = sorted(await h.E("Object.keys(PLK)"))
    assert chaves == sorted(onde), 'função do Plus sem etiqueta conferida: %s' % sorted(set(chaves) ^ set(onde))
    for gratis in (True, False):
        await h.E("localStorage.setItem('plsim','%s');plAfter();showCfg(5);exOpen();plMark(Q('irpdf'));IVX={im:'Casa',blob:new Blob(['x']),pages:1,imgs:null};exView(IVX);Q('ctitle').insertAdjacentHTML('afterend','<div id=gt></div>');Q('gt').innerHTML=goalsHtml()" % ('free' if gratis else ''))
        for k, q in onde.items():
            assert await h.E("!!document.querySelector(%r)" % q) == gratis, '%s: etiqueta %s' % (k, 'faltando no grátis' if gratis else 'aparecendo no Plus')
        await h.E("Q('gt').remove();Q('exv').hidden=true;exClose()")


async def t_gratis_ve_o_excel_e_baixa_so_a_lista(h):
    """Grátis: visualizar o Excel abre; baixar mostra o convite; a lista nunca mostra convite."""
    await h.pronto(DADOS + "localStorage.setItem('plsim','free');plAfter();window.DV=[];exDeliver=async function(f,s){DV.push(f[0].name.split('.').pop()+(s?'+':''))};0")
    await gera(h, 'xlsx')
    await h.E("Q('exview').click()")
    assert await h.E("[!Q('exv').hidden,document.querySelectorAll('#exvs .xtb button').length,DV.length]") == [True, 3, 0]
    await h.E("Q('exvp').click()")
    assert await h.E("[!!Q('pllk'),DV.length]") == [True, 0], 'o Excel saiu sem o Plus'
    await h.E("document.querySelector('#pllk .gn-2').click()")
    assert await h.E("[!!Q('pllk'),DV.join(),EX.fm]") == [False, 'csv', 'xlsx']
    await h.E("Q('exv').hidden=true"); await gera(h, 'csv')
    await h.E("DV=[];Q('exview').click();Q('exvsh').click();Q('exvp').click()"); await h.espera(300)
    assert await h.E("[!!Q('pllk'),DV.join()]") == [False, 'csv+,csv'], 'a lista é grátis e não pode pedir o Plus'


async def t_planilha_sem_banco_nem_digitos_do_cartao(h):
    """Política, 5: a parcela do cartão sai com o número da parcela, nunca com o banco ou os dígitos."""
    await h.pronto(DADOS + "KC.c=[{id:1,bk:'Nubank',nk:'Meu roxo',br:'m',fin:'4821',lim:3000,fc:28,vc:5,col:'#7B1F2A',pm:'c',x:0,at:1}];KC.b=[{id:7,c:1,d:'Fogão',cat:'Conforto',sub:'Casa',v:300,n:3,y:2026,m:0,day:3,seen:0}];KC.p={};KC.n=50;render()")
    c = (await gera(h, 'csv')).decode('utf-8-sig')
    z = zipfile.ZipFile(io.BytesIO(await gera(h, 'xlsx')))
    tudo = c + ''.join(z.read(n).decode() for n in z.namelist())
    assert '1/3' in c and 'Fogão' in c, 'a parcela não saiu na lista'
    assert not any(x in tudo for x in ('Nubank', 'Meu roxo', '4821')), 'dado do cartão no arquivo'
