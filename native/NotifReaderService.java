package com.caiograton.meubolso;

import android.app.Notification;
import android.content.Context;
import android.content.SharedPreferences;
import android.os.Bundle;
import android.service.notification.NotificationListenerService;
import android.service.notification.StatusBarNotification;
import org.json.JSONArray;
import org.json.JSONObject;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.HashSet;
import java.util.List;
import java.util.Set;

/**
 * Lançamento automático (Plus). Só guarda avisos dos apps que a pessoa escolheu no
 * Sigillum, e só título, texto, app e hora. Tudo fica neste aparelho, numa fila cifrada
 * pelo cofre do aparelho (Cofre); o app lê e depois avisa até onde leu, e só isso sai da fila. Nada sai do celular.
 */
public class NotifReaderService extends NotificationListenerService {
    static final String PREFS = "mb_au";
    static final int MAX = 200;
    static volatile AutoEntryPlugin plugin;
    static volatile NotifReaderService inst;

    @Override
    public void onListenerConnected() { inst = this; scanActive(); }

    @Override
    public void onListenerDisconnected() { if (inst == this) inst = null; }

    /** Lê os avisos que ainda estão na barra (de antes de ligar, ou de um banco marcado agora). */
    void scanActive() {
        try { StatusBarNotification[] a = getActiveNotifications(); if (a != null) guardar(a); } catch (Exception ignored) { }
    }

    /** Guarda de uma vez (uma gravação cifrada só) os avisos dos apps escolhidos e chama o app. */
    private void guardar(StatusBarNotification... a) {
        try {
            JSONArray l = new JSONArray();
            for (StatusBarNotification sbn : a) for (JSONObject o : read(sbn)) l.put(o);
            if (l.length() == 0) return;
            push(this, l);
            AutoEntryPlugin pl = plugin;
            if (pl != null) pl.posted();
        } catch (Exception ignored) { }
    }

    static Set<String> apps(Context c) {
        SharedPreferences p = c.getSharedPreferences(PREFS, MODE_PRIVATE);
        if (!p.getBoolean("on", false)) return new HashSet<>();
        String s = p.getString("apps", "");
        return new HashSet<>(Arrays.asList(s.isEmpty() ? new String[0] : s.split(",")));
    }

    private static String txt(Bundle ex, String k) {
        CharSequence cs = ex.getCharSequence(k);
        return cs == null ? "" : cs.toString();
    }

    @Override
    public void onNotificationPosted(StatusBarNotification sbn) { guardar(sbn); }

    /** Um aviso de app escolhido vira um item da fila; aviso com várias linhas (várias compras juntas) vira um item por linha. */
    private List<JSONObject> read(StatusBarNotification sbn) throws Exception {
        List<JSONObject> r = new ArrayList<>();
        String pkg = sbn == null ? null : sbn.getPackageName();
        if (pkg == null || pkg.equals(getPackageName()) || !apps(this).contains(pkg)) return r;
        Notification n = sbn.getNotification();
        if (n == null || (n.flags & Notification.FLAG_GROUP_SUMMARY) != 0 || sbn.isOngoing() || n.extras == null) return r;
        Bundle ex = n.extras;
        String title = txt(ex, Notification.EXTRA_TITLE), text = txt(ex, Notification.EXTRA_BIG_TEXT);
        if (text.isEmpty()) text = txt(ex, Notification.EXTRA_TEXT);
        CharSequence[] ln = ex.getCharSequenceArray(Notification.EXTRA_TEXT_LINES);
        List<String> ts = new ArrayList<>();
        if (ln != null && ln.length > 1) { for (CharSequence c : ln) if (c != null) ts.add(c.toString()); } else ts.add(text);
        for (String t : ts) {
            if (title.isEmpty() && t.isEmpty()) continue;
            JSONObject o = new JSONObject();
            o.put("pkg", pkg);
            o.put("title", title.length() > 200 ? title.substring(0, 200) : title);
            o.put("text", t.length() > 600 ? t.substring(0, 600) : t);
            o.put("when", sbn.getPostTime());
            // linha de aviso agrupado: a marca é o conteúdo da linha (o aviso é refeito a cada compra nova e as linhas mudam de lugar)
            o.put("key", ts.size() > 1 ? sbn.getKey() + "#" + t.hashCode() : sbn.getKey() + "|" + sbn.getPostTime());
            r.add(o);
        }
        return r;
    }

    /** Junta à fila sem repetir aviso já guardado. Passando de 200, os mais antigos saem: conta quantos e quando eram, para avisar. */
    static synchronized void push(Context c, JSONArray l) throws Exception {
        SharedPreferences p = c.getSharedPreferences(PREFS, MODE_PRIVATE);
        JSONArray q = fila(p), out = new JSONArray();
        Set<String> ks = new HashSet<>();
        for (int i = 0; i < q.length(); i++) ks.add(q.getJSONObject(i).optString("key"));
        for (int i = 0; i < l.length(); i++) if (ks.add(l.getJSONObject(i).optString("key"))) q.put(l.get(i));
        int cut = Math.max(0, q.length() - MAX), dn = p.getInt("dn", 0) + cut;
        JSONArray dw = new JSONArray(p.getString("dw", "[]"));
        for (int i = 0; i < cut; i++) dw.put(q.getJSONObject(i).optLong("when"));
        while (dw.length() > 3) dw.remove(0);
        for (int i = cut; i < q.length(); i++) out.put(q.get(i));
        p.edit().putString("q", Cofre.guardar(out.toString())).putInt("dn", dn).putString("dw", dw.toString()).apply();
        Fila.avisar(c, p, out.length(), cut > 0 ? dn : 0, dw);
    }

    /** Entrega a fila sem apagar: se o app fechar no meio da leitura, nada se perde. */
    static synchronized JSONArray peek(Context c) {
        return fila(c.getSharedPreferences(PREFS, MODE_PRIVATE));
    }

    /** O app leu até o aviso desta marca: só ele e os anteriores saem da fila (os que chegaram depois ficam). */
    static synchronized void ack(Context c, String last) throws Exception {
        SharedPreferences p = c.getSharedPreferences(PREFS, MODE_PRIVATE);
        JSONArray q = fila(p), out = new JSONArray();
        int n = -1;
        for (int i = 0; i < q.length(); i++) if (last.equals(q.getJSONObject(i).optString("key"))) n = i;
        for (int i = n + 1; i < q.length(); i++) out.put(q.get(i));
        SharedPreferences.Editor e = p.edit().putString("q", Cofre.guardar(out.toString())).remove("dn").remove("dw");
        if (out.length() < Fila.N[0]) { e.remove("lv"); Fila.limpar(c); }
        e.apply();
    }

    /** A fila fica cifrada pelo cofre do aparelho (Cofre). Fila antiga, sem cifra, é lida como está. */
    private static JSONArray fila(SharedPreferences p) {
        try { return new JSONArray(Cofre.abrir(p.getString("q", "[]"))); }
        catch (Exception e) { return new JSONArray(); }
    }
}
