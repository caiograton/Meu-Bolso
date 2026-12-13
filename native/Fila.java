package com.caiograton.meubolso;

import android.app.NotificationChannel;
import android.app.NotificationManager;
import android.app.PendingIntent;
import android.content.Context;
import android.content.SharedPreferences;
import android.os.Build;
import androidx.core.app.NotificationCompat;
import org.json.JSONArray;
import org.json.JSONObject;
import java.text.SimpleDateFormat;
import java.util.Date;
import java.util.Locale;

/**
 * Avisos do Android sobre a fila do Lançamento automático, com o app fechado: 150, 175 e 200 de 200,
 * e os avisos antigos apagados para caber o novo (só a data e a hora deles, numa notificação que se atualiza).
 * Os textos vêm do app, no idioma dele (AutoEntryPlugin.config).
 */
final class Fila {
    static final int[] N = {150, 175, 200};
    private static final String CH = "fila";
    private static final int ID_NIVEL = 4201, ID_CORTE = 4202;

    static void avisar(Context c, SharedPreferences p, int n, int dn, JSONArray dw) {
        try {
            JSONObject t = new JSONObject(p.getString("tx", "{}"));
            if (dn > 0) {
                SimpleDateFormat f = new SimpleDateFormat(t.optString("dt", "dd/MM HH:mm"), Locale.getDefault());
                StringBuilder d = new StringBuilder();
                int k = dw.length(), mais = dn - k;
                for (int i = 0; i < k; i++) {
                    if (i > 0) d.append(i == k - 1 && mais == 0 ? t.optString("e", " & ") : ", ");
                    d.append(f.format(new Date(dw.getLong(i))));
                }
                if (mais > 0) d.append(t.optString("mais", " +{n}").replace("{n}", String.valueOf(mais)));
                JSONArray a = t.optJSONArray(dn == 1 ? "d1" : "dn");
                if (a != null) mostrar(c, t, ID_CORTE, a.optString(0).replace("{n}", String.valueOf(dn)), a.optString(1).replace("{d}", d));
            }
            int lv = p.getInt("lv", 0), k = -1;
            for (int i = 0; i < N.length; i++) if (n >= N[i] && lv < N[i]) k = i;
            if (k < 0) return;
            p.edit().putInt("lv", N[k]).apply();
            JSONArray a = t.optJSONArray("n" + N[k]);
            if (a != null) mostrar(c, t, ID_NIVEL, a.optString(0), a.optString(1));
        } catch (Exception ignored) { }
    }

    /** O app leu a fila: os avisos dela saem da barra. */
    static void limpar(Context c) {
        NotificationManager nm = (NotificationManager) c.getSystemService(Context.NOTIFICATION_SERVICE);
        nm.cancel(ID_NIVEL);
        nm.cancel(ID_CORTE);
    }

    private static void mostrar(Context c, JSONObject t, int id, String title, String text) {
        NotificationManager nm = (NotificationManager) c.getSystemService(Context.NOTIFICATION_SERVICE);
        if (Build.VERSION.SDK_INT >= 26) nm.createNotificationChannel(new NotificationChannel(CH, t.optString("ch", "Sigillum"), NotificationManager.IMPORTANCE_DEFAULT));
        PendingIntent pi = PendingIntent.getActivity(c, id, c.getPackageManager().getLaunchIntentForPackage(c.getPackageName()), PendingIntent.FLAG_IMMUTABLE | PendingIntent.FLAG_UPDATE_CURRENT);
        nm.notify(id, new NotificationCompat.Builder(c, CH).setSmallIcon(R.drawable.ic_stat_sigillum)
                .setContentTitle(title).setContentText(text).setStyle(new NotificationCompat.BigTextStyle().bigText(text))
                .setContentIntent(pi).setAutoCancel(true).setOnlyAlertOnce(id == ID_CORTE).build());
    }
}
