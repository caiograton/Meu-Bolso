"""Correções da 0.2.85, confirmadas no celular."""

async def t_seus_dados_no_idioma_do_app(h):
    """A seção "Seus dados" (Backups) em Segurança aparece no idioma do app, nunca presa em outro."""
    await h.pronto()
    await h.E("Q('cbg').classList.add('open');showCfg(4)"); await h.espera(400)
    pt = await h.E("Q('cv4').textContent")
    assert 'Seus dados' in pt and 'Backups' in pt, 'em português não achei Seus dados/Backups'
    assert 'Your data' not in pt, 'Seus dados saiu em inglês com o app em português'
    await h.E("setLang('en');showCfg(4)"); await h.espera(500)
    en = await h.E("Q('cv4').textContent")
    assert 'Seus dados' not in en and 'Automático, criar agora' not in en, 'Seus dados ficou em português com o app em inglês'
