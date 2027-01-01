"""Importar extrato: moeda e sentido perguntados antes de confirmar, e aviso quando não há saldo (dados inventados)."""
from v02171 import DADOS

CSV = "Data,Descrição,Valor%s\n02/12/2026,Tesco,23.40\n03/12/2026,Netflix,12.99\n04/12/2026,Aluguel,700.00\n"
ABRE = "imPick(new File([%s],'x.csv')).then(function(){return IM?[Q('imok').disabled,IM.items.map(imFmt)]:Q('immsg').textContent})"

async def t_moeda_e_sentido_antes_de_confirmar(h):
    import json
    await h.pronto(DADOS)
    r = await h.E(ABRE % json.dumps(CSV % ""))
    assert r[0] and r[1][0] == "23,40", r
    r = await h.E("(function(){imResp('c','EUR');var a=Q('imok').disabled;imResp('d','s');return [a,Q('imok').disabled,IM.items.map(function(x){return [x.t,x.cur,x.tx.amt]})]})()")
    assert r[0] and not r[1] and r[2][0] == ["s", "EUR", -23.4], r

async def t_sem_saldo_diz_o_que_leu(h):
    import json
    await h.pronto(DADOS)
    r = await h.E(ABRE % json.dumps(CSV.replace(",23.40", ",-23.40") % " (EUR)") + ".then(function(r){return [r[0],document.querySelector('#imb .imbn b').textContent]})")
    assert r == [False, "Sem saldo para conferir"], r

async def t_linha_de_total_nao_vira_lancamento(h):
    """"Total income" e "Total expenses" no fim do extrato não entram como lançamento."""
    import json
    await h.pronto(DADOS)
    csv = "Date,Description,Amount (EUR)\n02/12/2026,Tesco,-23.40\n03/12/2026,Salary,1850.00\n04/12/2026,Rent,-700.00\n,Total income,1850.00\n,Total expenses,-723.40\n"
    r = await h.E("imPick(new File([%s],'x.csv')).then(function(){return IM?IM.items.map(function(x){return x.tx.amt}):Q('immsg').textContent})" % json.dumps(csv))
    assert r == [-23.4, 1850, -700], r

async def t_desfazer_igual_nas_tres_listas(h):
    """Planilha, extrato e fatura usam a mesma linha e a mesma janela; dá para manter os editados."""
    await h.pronto(DADOS)
    r = await h.E("""(async()=>{IMPS=[{id:1,name:'planilha',at:Date.now(),xl:1},{id:2,name:'AIB',from:'2026-10-01',to:'2026-10-31',at:Date.now()}];
     [[1,2],[2,3]].forEach(a=>{for(let i=0;i<a[1];i++)entries.push({id:nid++,t:'s',val:5,cat:'',sub:'',desc:'x'+i,y:2026,m:9,day:i+1,imp:a[0],ied:a[0]===2&&i===0?1:undefined})});
     KC.c.push({id:991,bk:'Nubank',fin:'4417',lim:1,fc:28,vc:5,br:'m',col:'#6B2FA0'});FATS=[{id:'fa',c:991,bk:'Nubank',fin:'4417',K:2026*12,n:1}];imHist();fatList();
     const b=[...document.querySelectorAll('#xplist .undo,#imlist .undo,#falist .undo')].map(x=>x.textContent);
     document.querySelector('#imlist .undo').click();const k=!!Q('faunk');Q('faunk').click();await new Promise(z=>setTimeout(z,260));
     const n=entries.filter(e=>/^x\\d$/.test(e.desc)).length;document.querySelector('#xplist .undo').click();const k2=!!Q('faunk');Q('faunok').click();await new Promise(z=>setTimeout(z,260));
     document.querySelector('#falist .undo').click();Q('faunok').click();
     return{b,k,k2,n,fim:entries.filter(e=>/^x\\d$/.test(e.desc)).length,f:FATS.length,i:IMPS.length}})()""")
    assert r == {'b': ['Desfazer'] * 3, 'k': True, 'k2': False, 'n': 3, 'fim': 1, 'f': 0, 'i': 0}, r

async def t_fatura_sem_moeda_pergunta(h):
    """Fatura que não diz a moeda: Importar fica apagado até a resposta, e a categoria já escolhida não se perde."""
    await h.pronto(DADOS)
    r = await h.E("""(async()=>{imRate=async()=>1.2;KC.c.push({id:992,bk:'HSBC',fin:'1',lim:1,fc:28,vc:5,br:'v',col:'#23405C'});const d=new Date(2026,11,2);
     FAT={r:{ok:1,tx:[{date:d,desc:'Tesco',raw:'Tesco',v:10}],total:10,soma:10,chk:{st:'ok'},cur:'',qc:true}};await fatReview(FAT.r,992);
     const a=[Q('fafok').disabled,document.querySelector('#fafat .fatot b').textContent];FAT.rows[0].cat='Lazer';
     document.querySelector('#fafat [data-imc=GBP]').click();await new Promise(z=>setTimeout(z,1300));
     const b=[Q('fafok').disabled,FAT.conv,FAT.rows[0].cat];fatAbort();return[a,b]})()""")
    assert r == [[True, '10,00'], [False, True, 'Lazer']], r

async def t_ajuda_ao_desenvolvedor_igual_em_todos(h):
    """Extrato, fatura e aviso abrem a mesma tela completa, e nenhum nome ou número sai do celular."""
    await h.pronto(DADOS)
    r = await h.E("""(async()=>{nome='Caio Graton';const o={},w=()=>new Promise(z=>setTimeout(z,1300)),csv='Data;Historico;Valor;Saldo\\nabc;Maria Souza 123;;',v=async k=>{await w();const q=Q('qov');Q('hpv').click();
      o[k]={p:['hpa','hpm','hpn','hpx','hpv'].every(i=>Q(i)),d:Q('hpm').disabled,li:q.querySelectorAll('.hpli>div').length,h:q.querySelector('h4').textContent,t:Q('hpsp').textContent};Q('hpn').click();o[k].c=!!Q('hpcf');Q('hpcfn').click();await w();o[k].f=!Q('qov')};
     await imPick(new File([csv],'extrato.csv'));document.querySelector('[data-hpl]').click();await v('nada');
     await imPick(new File(['Data;Descricao;Valor;Saldo\\n02/12/2026;Tesco;-20,00;80,00\\n03/12/2026;Maria Souza;-10,00;60,00\\n04/12/2026;Luas;-5,00;55,00\\n'],'b.csv'));imResp('c','EUR');await imConfirm();const at=async f=>{for(let i=0;i<60&&!f();i++)await new Promise(z=>setTimeout(z,100))};await at(()=>Q('imdone').classList.contains('open')||Q('imvc'));if(Q('imvc')){[...document.querySelectorAll('#imvc button')].pop().click();await at(()=>Q('imdone').classList.contains('open'))}Q('imdok').click();await at(()=>Q('qov'));o.imq=Q('imq').classList.contains('open');await v('bad');
     hpEsc();o.esc=document.querySelectorAll('[data-hpe]').length;Q('hpesn').click();const n=entries.length;await hpArq('extrato',new File(['Data;Valor (EUR)\\n02/12/2026;-20,00\\n03/12/2026;-10,00\\n'],'c.csv'));await at(()=>Q('qov'));o.imp=entries.length-n;await v('man');
     fatHelp({src:{t:csv},lb:[],tx:[]},'Cartão do João');await v('fatura');
     auHelp({pkg:'com.revolut.revolut'},{t:'Oi, Caio!',x:'[valor] em [nome]'},'n');await v('aviso');return o})()""")
    assert not r.pop('imq') and r.pop('esc') == 2 and r.pop('imp') == 0, r
    for k, x in r.items():
        assert x['p'] and x['d'] and x['li'] == 2 and x['c'] and x['f'], (k, x)
        assert not any(w in x['t'] for w in ('Maria', 'Souza', 'Tesco', 'Caio', 'João', '123', '80,00')), (k, x['t'])
    assert [r[k]['h'] for k in ('nada', 'fatura', 'aviso')] == ['Ensine este extrato ao Sigillum', 'Ensine esta fatura ao Sigillum', 'Ensine este aviso ao Sigillum'], r
    assert 'leitura: nada' in r['nada']['t'] and 'leitura: saldo não fecha' in r['bad']['t'] and 'pedido da pessoa' in r['man']['t'], r
