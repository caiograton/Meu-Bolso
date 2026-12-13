package com.caiograton.meubolso;

import android.Manifest;
import android.content.ContentResolver;
import android.content.ActivityNotFoundException;
import android.content.ContentValues;
import android.content.Intent;
import android.database.Cursor;
import android.net.Uri;
import android.os.Build;
import android.os.Environment;
import android.provider.MediaStore;
import android.util.Base64;
import com.getcapacitor.JSObject;
import com.getcapacitor.PermissionState;
import com.getcapacitor.Plugin;
import com.getcapacitor.PluginCall;
import com.getcapacitor.PluginMethod;
import com.getcapacitor.annotation.CapacitorPlugin;
import com.getcapacitor.annotation.Permission;
import com.getcapacitor.annotation.PermissionCallback;
import androidx.core.content.FileProvider;
import java.io.ByteArrayOutputStream;
import java.io.File;
import java.io.FileOutputStream;
import java.io.InputStream;
import java.io.OutputStream;

/**
 * Salva um arquivo de verdade na pasta Downloads do aparelho (sem abrir o menu de compartilhar).
 * Android 10 ou mais novo: MediaStore (não precisa de permissão). Mais antigo: pasta pública + permissão de gravação.
 * Também recebe o backup aberto de fora (tocar no arquivo no WhatsApp/Drive/Arquivos ou compartilhar para o app)
 * e envia o backup com o tipo próprio, para outros apps saberem que é do Sigillum.
 */
@CapacitorPlugin(
    name = "FileSave",
    permissions = { @Permission(alias = "storage", strings = { Manifest.permission.WRITE_EXTERNAL_STORAGE }) }
)
public class FileSavePlugin extends Plugin {
    static final String BK = "application/vnd.sigillum.backup";

    @Override
    public void load() {
        Intent i = getActivity().getIntent();
        if (i != null && (i.getFlags() & Intent.FLAG_ACTIVITY_LAUNCHED_FROM_HISTORY) == 0) recebido(i);
    }

    @Override
    protected void handleOnNewIntent(Intent i) {
        recebido(i);
    }

    /** Lê uma vez (até 25 MB) só o arquivo que a pessoa escolheu abrir com o app; o endereço não é guardado. O app confere se é backup e pede a senha. */
    private void recebido(Intent i) {
        if (i == null) return;
        Uri u = Intent.ACTION_VIEW.equals(i.getAction()) ? i.getData() : Intent.ACTION_SEND.equals(i.getAction()) ? (Uri) i.getParcelableExtra(Intent.EXTRA_STREAM) : null;
        if (u == null || !"content".equals(u.getScheme())) return;
        i.setAction(null);
        new Thread(() -> {
            JSObject r = new JSObject();
            try (InputStream in = getContext().getContentResolver().openInputStream(u)) {
                ByteArrayOutputStream b = new ByteArrayOutputStream();
                byte[] k = new byte[65536];
                for (int n; in != null && (n = in.read(k)) > 0; ) {
                    b.write(k, 0, n);
                    if (b.size() > 25 << 20) throw new java.io.IOException("grande");
                }
                r.put("t", b.toString("UTF-8"));
            } catch (Exception e) {
                r.put("t", "");
            }
            notifyListeners("backup", r, true);
        }).start();
    }

    @PluginMethod
    public void save(PluginCall call) {
        if (call.getString("name") == null || call.getString("data") == null) {
            call.reject("args");
            return;
        }
        if (Build.VERSION.SDK_INT < 29 && getPermissionState("storage") != PermissionState.GRANTED) {
            requestPermissionForAlias("storage", call, "storageResult");
            return;
        }
        doSave(call);
    }

    @PermissionCallback
    private void storageResult(PluginCall call) {
        if (getPermissionState("storage") == PermissionState.GRANTED) doSave(call);
        else call.reject("perm");
    }

    private void doSave(PluginCall call) {
        String name = call.getString("name").replaceAll("[\\\\/:*?\"<>|\\p{Cntrl}]", "_").replaceAll("^\\.+", "_");
        if (name.length() > 120) name = name.substring(name.length() - 120);
        if (name.isEmpty()) name = "arquivo";
        String mime = call.getString("mime", "application/octet-stream");
        if (!mime.matches("application/pdf|image/jpeg|image/png|text/csv|application/json|text/plain|application/vnd\\.sigillum\\.backup")) mime = "application/octet-stream";
        String b64 = call.getString("data");
        if (b64.length() > 60_000_000) { call.reject("args"); return; }
        try {
            byte[] bytes = Base64.decode(call.getString("data"), Base64.DEFAULT);
            JSObject o = new JSObject();
            if (Build.VERSION.SDK_INT >= 29) {
                ContentResolver cr = getContext().getContentResolver();
                ContentValues v = new ContentValues();
                v.put(MediaStore.MediaColumns.DISPLAY_NAME, name);
                v.put(MediaStore.MediaColumns.MIME_TYPE, mime);
                v.put(MediaStore.MediaColumns.RELATIVE_PATH, Environment.DIRECTORY_DOWNLOADS + ("sigillum".equals(call.getString("sub", "")) ? "/Sigillum" : ""));
                v.put(MediaStore.MediaColumns.IS_PENDING, 1);
                Uri uri = cr.insert(MediaStore.Downloads.EXTERNAL_CONTENT_URI, v);
                if (uri == null) { call.reject("fail"); return; }
                try (OutputStream out = cr.openOutputStream(uri)) {
                    if (out == null) { call.reject("fail"); return; }
                    out.write(bytes);
                }
                ContentValues done = new ContentValues();
                done.put(MediaStore.MediaColumns.IS_PENDING, 0);
                cr.update(uri, done, null, null);
                o.put("uri", uri.toString());
                o.put("open", true);
            } else {
                File dir = Environment.getExternalStoragePublicDirectory(Environment.DIRECTORY_DOWNLOADS);
                if ("sigillum".equals(call.getString("sub", ""))) dir = new File(dir, "Sigillum");
                if (!dir.exists()) dir.mkdirs();
                File f = new File(dir, name);
                try (FileOutputStream out = new FileOutputStream(f)) {
                    out.write(bytes);
                }
                o.put("uri", f.getAbsolutePath());
            }
            o.put("name", name);
            o.put("size", bytes.length);
            call.resolve(o);
        } catch (Exception e) {
            call.reject("fail");
        }
    }

    /** Só aceita o endereço de um arquivo de Downloads (content://media/<volume>/downloads/<número>), conferido parte por parte, não só pelo começo do texto. */
    private static Uri dlUri(String u) {
        if (u == null || Build.VERSION.SDK_INT < 29) return null;
        Uri x = Uri.parse(u);
        java.util.List<String> a = x.getPathSegments();
        return "content".equals(x.getScheme()) && MediaStore.AUTHORITY.equals(x.getAuthority()) && a.size() == 3 && "downloads".equals(a.get(1)) && a.get(2).matches("\\d+") ? x : null;
    }

    /** Android 9 ou mais antigo: só um arquivo de dentro da pasta Downloads (não aceita "Download2" nem "../"). */
    private static File dlFile(String u) throws java.io.IOException {
        if (u == null || Build.VERSION.SDK_INT >= 29) return null;
        File f = new File(u);
        return f.getCanonicalPath().startsWith(Environment.getExternalStoragePublicDirectory(Environment.DIRECTORY_DOWNLOADS).getCanonicalPath() + File.separator) ? f : null;
    }

    /** Abre no leitor de PDF um arquivo que este app acabou de salvar em Downloads (Android 10 ou mais novo). */
    @PluginMethod
    public void open(PluginCall call) {
        Uri x = dlUri(call.getString("uri"));
        if (x == null) {
            call.reject("args");
            return;
        }
        try {
            Intent i = new Intent(Intent.ACTION_VIEW);
            i.setDataAndType(x, "application/pdf");
            i.addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION | Intent.FLAG_ACTIVITY_NEW_TASK);
            getContext().startActivity(i);
            call.resolve();
        } catch (ActivityNotFoundException e) {
            call.reject("noapp");
        } catch (Exception e) {
            call.reject("fail");
        }
    }

    /** Abre o "Enviar para…" com um backup que este app salvou em Downloads, marcado com o tipo próprio do Sigillum. */
    @PluginMethod
    public void share(PluginCall call) {
        try {
            Uri x = dlUri(call.getString("uri"));
            File f = dlFile(call.getString("uri"));
            if (x == null && f != null) x = FileProvider.getUriForFile(getContext(), getContext().getPackageName() + ".fileprovider", f);
            if (x == null) {
                call.reject("args");
                return;
            }
            Intent s = new Intent(Intent.ACTION_SEND).setType(BK).putExtra(Intent.EXTRA_STREAM, x).addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION);
            getContext().startActivity(Intent.createChooser(s, call.getString("title", "")).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK));
            call.resolve();
        } catch (Exception e) {
            call.reject("fail");
        }
    }

    /** Confere se um arquivo que este app salvou em Downloads ainda existe; devolve nome, pasta e tamanho atuais (só consulta, não lê o conteúdo). */
    @PluginMethod
    public void check(PluginCall call) {
        JSObject o = new JSObject();
        o.put("ok", false);
        try {
            Uri x = dlUri(call.getString("uri"));
            File f = dlFile(call.getString("uri"));
            if (x != null) {
                String[] cols = {MediaStore.MediaColumns.DISPLAY_NAME, MediaStore.MediaColumns.RELATIVE_PATH, MediaStore.MediaColumns.SIZE};
                try (Cursor c = getContext().getContentResolver().query(x, cols, null, null, null)) {
                    if (c != null && c.moveToFirst()) {
                        o.put("ok", true); o.put("name", c.getString(0)); o.put("dir", c.getString(1)); o.put("size", c.getLong(2)); o.put("open", true);
                    }
                }
            } else if (f != null && f.isFile()) {
                o.put("ok", true); o.put("name", f.getName()); o.put("dir", f.getParentFile().getName()); o.put("size", f.length());
            }
        } catch (Exception e) {
            o.put("ok", false);
        }
        call.resolve(o);
    }

    /** Apaga um arquivo que este app salvou em Downloads (usado para manter só os últimos backups automáticos). */
    @PluginMethod
    public void remove(PluginCall call) {
        try {
            Uri x = dlUri(call.getString("uri"));
            File f = dlFile(call.getString("uri"));
            if (x != null) getContext().getContentResolver().delete(x, null, null);
            else if (f != null) f.delete();
            else { call.reject("args"); return; }
            call.resolve();
        } catch (Exception e) {
            call.reject("fail");
        }
    }
}
