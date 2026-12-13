"""Correção da 0.2.130, confirmada no celular: o backup .sgl abre pelo WhatsApp e pelo app Arquivos (o Android entrega a extensão .sgl como documento do StarOffice)."""
import os, re

PATCH = os.path.join(os.path.dirname(__file__), '..', '..', 'native', 'patch-android.sh')


async def t_sgl_abre_de_fora(h):
    """A regra de "Abrir com" do Android inclui o tipo próprio, o tipo que o Android dá ao .sgl e o arquivo genérico."""
    s = open(PATCH, encoding='utf-8').read()
    f = re.search(r'<intent-filter>(?:(?!</intent-filter>).)*vnd\.sigillum\.backup.*?</intent-filter>', s)
    assert f, 'a regra de abrir o backup sumiu do patch-android.sh'
    for t in ('application/vnd.sigillum.backup', 'application/vnd.stardivision.writer-global', 'application/octet-stream'):
        assert 'android:mimeType="%s"' % t in f.group(0), 'falta o tipo ' + t
    for a in ('VIEW', 'SEND'):
        assert 'android.intent.action.' + a in f.group(0), 'falta a ação ' + a
