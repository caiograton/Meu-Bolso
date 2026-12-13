"""Correções da 0.2.134, confirmadas no celular: abertura sem piscar a tela de bloqueio, aviso aberto que fecha arrastando sem ficar vermelho,
marcar como lido sem voltar ao topo, Lançamento rápido sem o Resumo ao fechar e sem reabrir pelos apps recentes."""
import os, re

NAT = os.path.join(os.path.dirname(__file__), '..', '..', 'native')

AVISOS = ("var a=[];for(var i=0;i<30;i++)a.push({id:'t'+i,ty:'nov',t:'Teste '+i,x:'Texto do aviso '+i,a:'',act:'',at:Date.now()-i*1000,r:false});"
          "avSave(a);avPage(false)")
# arrasto de dedo feito dentro da página (o toque simulado do Chrome repete pontos antigos)
ARRASTA = """(a)=>new Promise(res=>{var w=document.querySelectorAll('#avpg .avsw')[a.i],it=w.querySelector('.av-it'),r=it.getBoundingClientRect(),y=r.top+r.height/2,x0=r.left+r.width/2,rt=false;
function P(t,x){it.dispatchEvent(new PointerEvent(t,{bubbles:true,pointerId:1,clientX:x,clientY:y,pointerType:'touch',isPrimary:true}))}
P('pointerdown',x0);var k=0;var iv=setInterval(function(){k++;P('pointermove',x0+a.dx*k/12);if(w.classList.contains('rt'))rt=true;
if(k>=12){clearInterval(iv);P('pointerup',x0+a.dx);setTimeout(function(){res({rt:rt,aberto:AVOP===w,existe:document.body.contains(w)})},450)}},16)})"""
MEIO = "(()=>{var L=[].slice.call(document.querySelectorAll('#avpg .avsw'));for(var k=0;k<L.length;k++){if(L[k].getBoundingClientRect().top>300)return k}})()"


async def t_abertura_cobre_o_bloqueio(h):
    """A tela de abertura fica por cima da tela de bloqueio (que já começa ligada), e o bloqueio por cima de todas as outras janelas."""
    await h.pronto()
    z = await h.E("[+getComputedStyle(Q('splash')).zIndex,+getComputedStyle(Q('lock')).zIndex]")
    assert z[0] > z[1], 'a tela de bloqueio aparece por cima da abertura: %s' % z
    assert z[1] >= 140, 'o bloqueio não está mais por cima das janelas (sino): %s' % z


async def t_aviso_aberto_fecha_sem_apagar(h):
    """Com o aviso aberto em "Marcar como lido", arrastar para a direita só fecha: não fica vermelho nem apaga; arrasto curto o deixa aberto."""
    await h.pronto(AVISOS)
    await h.espera(600)
    i = await h.E(MEIO)
    r = await h.pg.evaluate(ARRASTA, {'i': i, 'dx': -140})
    assert r['aberto'], 'o aviso não abriu em Marcar como lido'
    r = await h.pg.evaluate(ARRASTA, {'i': i, 'dx': 20})
    assert r['aberto'] and not r['rt'], 'arrasto curto fechou o aviso ou ficou vermelho: %s' % r
    r = await h.pg.evaluate(ARRASTA, {'i': i, 'dx': 300})
    assert not r['rt'], 'o aviso aberto ficou vermelho (Apagar) ao ser arrastado para fechar'
    assert r['existe'] and not r['aberto'], 'o aviso aberto foi apagado ou não fechou: %s' % r


async def t_marcar_lido_mantem_rolagem(h):
    """Marcar um aviso como lido pelo gesto deixa a lista onde estava (antes voltava ao topo)."""
    await h.pronto(AVISOS)
    await h.espera(600)
    await h.E("Q('avpg').querySelector('.cfb').scrollTop=700")
    await h.espera(300)
    i = await h.E(MEIO)
    await h.pg.evaluate(ARRASTA, {'i': i, 'dx': -140})
    await h.E("document.querySelectorAll('#avpg .avsw')[%d].querySelector('[data-avrd]').click()" % i)
    await h.espera(700)
    y = await h.E("Q('avpg').querySelector('.cfb').scrollTop")
    assert y > 600, 'a lista voltou para o topo (rolagem %s)' % y
    lido = await h.E("!document.querySelectorAll('#avpg .avsw')[%d].querySelector('.av-it').classList.contains('nw')" % i)
    assert lido, 'o aviso não ficou lido'


async def t_rapido_fecha_sem_mostrar_o_resumo(h):
    """Aberto pelo widget, Fechar mantém a cortina bordô depois de pedir ao Android para fechar o app (o Resumo não aparece no fim)."""
    await h.pronto("window.Capacitor=window.Capacitor||{};Capacitor.Plugins=Capacitor.Plugins||{};"
                   "Capacitor.Plugins.App={exitApp:function(){window.SAIU=Date.now()},minimizeApp:function(){}}")
    await h.E("qkOpen();QK.w=true")
    await h.espera(1200)
    await h.E("qkClose()")
    await h.espera(1400)
    r = await h.E("({saiu:!!window.SAIU,cl:Q('qkw').className})")
    assert r['saiu'], 'o app não pediu para fechar'
    assert 'open' in r['cl'] and 'out' in r['cl'], 'a cortina saiu logo depois de fechar o app: %s' % r['cl']


async def t_recentes_nao_repetem_widget_atalho_backup(h):
    """Voltar pelos apps recentes não reabre o Lançamento rápido, um atalho do ícone nem um backup aberto de fora."""
    s = open(os.path.join(NAT, 'patch-android.sh'), encoding='utf-8').read()
    m = s[s.index('class MainActivity'):]
    oc = m[m.index('void onCreate'):m.index('onNewIntent')]
    assert 'FLAG_ACTIVITY_LAUNCHED_FROM_HISTORY' in oc, 'onCreate não confere se veio dos recentes'
    for a in ('ACTION_QUICK', 'ACTION_SHORT'):
        assert re.search(r'if \(!hist && QuickWidgetPlugin\.%s\.equals' % a, oc), a + ' é tratado mesmo vindo dos recentes'
    f = open(os.path.join(NAT, 'FileSavePlugin.java'), encoding='utf-8').read()
    ld = f[f.index('public void load()'):f.index('handleOnNewIntent')]
    assert 'FLAG_ACTIVITY_LAUNCHED_FROM_HISTORY' in ld, 'o backup aberto de fora volta a ser lido ao reabrir pelos recentes'
