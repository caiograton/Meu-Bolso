"""Correções da 0.2.142, confirmadas no celular: na primeira abertura pelo widget não aparece mais o cartão de boas-vindas por cima
do Lançamento rápido (só a mensagem, e o app fecha), o widget não mostra mais valor de Lançamento automático, e o selo do widget
só responde ao próprio widget."""
import os

NAT = os.path.join(os.path.dirname(__file__), '..', '..', 'native')
CAP = ("window.EXITS=0;window.SYNCS=[];window.Capacitor={isNativePlatform:function(){return true},isPluginAvailable:function(n){return n==='QuickWidget'||n==='App'},"
       "Plugins:{QuickWidget:{quickPending:function(){return Promise.resolve({pending:%s})},sync:function(o){SYNCS.push(o.value);return Promise.resolve()},"
       "shortPending:function(){return Promise.resolve({})}},App:{exitApp:function(){EXITS++},minimizeApp:function(){},addListener:function(){return{remove:function(){}}}}}};")


async def t_primeira_vez_pelo_widget_so_mensagem(h):
    """Sem a apresentação feita, abrir pelo widget mostra só a mensagem (um botão, sem teclado), sem apresentação nem boas-vindas; Fechar fecha o app."""
    await h.pg.context.add_init_script(CAP % 'true')
    await h.pg.reload()
    await h.espera(600)
    assert not await h.E("!!Q('gqdlg')"), 'a mensagem apareceu antes de terminar a abertura do Lançamento rápido'
    await h.espera(2400)
    r = await h.E("({d:!!Q('gqdlg'),b:Q('gqdlg')?Q('gqdlg').querySelectorAll('button').length:0,ob:!!Q('ob'),wel:!!Q('obwel'),f:document.activeElement&&document.activeElement.id})")
    assert r['d'] and r['b'] == 1, 'a mensagem da primeira vez não apareceu com um botão só: %s' % r
    assert not r['ob'] and not r['wel'], 'a apresentação ou as boas-vindas apareceram pelo widget: %s' % r
    assert r['f'] != 'qkv', 'o teclado abriu por baixo da mensagem'
    await h.E("Q('gqdlg').dispatchEvent(new MouseEvent('click',{bubbles:true}))")
    await h.espera(300)
    assert await h.E("!!Q('gqdlg')"), 'tocar fora fechou a mensagem'
    await h.E("document.querySelector('#gqdlg [data-gqy]').click()")
    await h.espera(300)
    assert await h.E("EXITS") == 1, 'Fechar não fechou o app'


async def t_widget_so_lancamento_rapido(h):
    """O widget recebe só o valor do último Lançamento rápido, mesmo com um Lançamento automático mais novo."""
    await h.pronto()
    await h.E(CAP % 'false')
    await h.E("var n=new Date();function M(o){entries.push(Object.assign({id:nid++,t:'s',cat:'',sub:'',desc:'',goal:'',cc:null,rate:1,y:n.getFullYear(),m:n.getMonth(),day:n.getDate()},o))}"
              "M({desc:'Rápido',val:7,qk:1,qq:1,tm:'10:00'});M({desc:'Auto',val:99,qk:1,tm:'11:00',au:{p:'x',w:Date.now()}});qkSync()")
    await h.espera(700)
    v = await h.E("SYNCS[SYNCS.length-1]")
    assert v and '7' in v and '99' not in v, 'o widget recebeu valor que não é do Lançamento rápido: %s' % v


async def t_selo_widget_so_do_proprio_widget(h):
    """O pedido de esconder/mostrar o valor do widget só vale com o código do Sigillum (outros apps não conseguem revelar o valor)."""
    s = open(os.path.join(NAT, 'widget', 'QuickWidgetProvider.java'), encoding='utf-8').read()
    rec = s[s.index('public void onReceive'):s.index('static final String ACTION_MIDNIGHT')]
    assert 'ACTION_TOGGLE.equals(a)' in rec and 'key(context).equals(intent.getStringExtra("k"))' in rec, 'o selo do widget aceita pedido sem o código'
    assert 't.putExtra("k", key(context))' in s, 'o selo do próprio widget não manda o código'
