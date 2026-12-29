"""Conferir por mês (0.2.184)."""
from v02177 import abre

ANO = "(function(){var t=new Date();return[t.getFullYear(),t.getMonth()]})()"
CK = "(function(){var e=document.querySelector('.ac-d .ac-ck');return e?e.classList.contains('on'):null})()"


async def t_conferido_so_no_mes_conferido(h):
    """Cadastrar o banco não confere; conferir um mês não confere os outros, nem o passado nem o futuro."""
    await abre(h)
    await h.E("localStorage.setItem('plsim','');isPlus=function(){return true};AC.a=[{i:1,n:'Wise',cu:'EUR',c:'#2BB34A',d:0,v:500,s:exIso(new Date(new Date().getFullYear(),new Date().getMonth()-3,1)),x:1,k:'',h:[]}];AC.n=2;AC.s={};AC.m=[];"
              "rules=[{id:900,t:'e',cat:'',sub:'Salário',desc:'Salário',val:600,cc:null,rate:null,day:28,start:ym(new Date().getFullYear(),new Date().getMonth()),end:null,ac:1}];0")
    y, m = await h.E(ANO)
    async def ve(d):
        k = y * 12 + m + d
        await h.E("cur={y:%d,m:%d};acGo(1);0" % (k // 12, k % 12)); await h.espera(150)
        return await h.E(CK)
    assert [await ve(d) for d in (-1, 0, 1, 2)] == [False] * 4, 'nenhum mês pode começar conferido'
    await ve(0); await h.E("document.querySelector('.ac-d .ac-ck').click();0"); await h.espera(300)
    await h.E("(function(){var o=Q('acov'),i=o.querySelector('input[type=text]');i.value=String(Math.round(Math.abs(acAll()[1].b)*100));i.dispatchEvent(new Event('input',{bubbles:true}));o.querySelector('[data-z=k]').click()})();0"); await h.espera(300)
    assert [await ve(d) for d in (-1, 0, 1, 2)] == [False, True, False, False], 'só o mês conferido fica verde'
