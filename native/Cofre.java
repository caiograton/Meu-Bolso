package com.caiograton.meubolso;

import android.security.keystore.KeyGenParameterSpec;
import android.security.keystore.KeyProperties;
import android.util.Base64;
import java.nio.charset.StandardCharsets;
import java.security.Key;
import java.security.KeyStore;
import javax.crypto.Cipher;
import javax.crypto.KeyGenerator;
import javax.crypto.SecretKey;
import javax.crypto.spec.GCMParameterSpec;

/**
 * Cofre do aparelho: uma chave AES-256 criada e guardada no Android Keystore.
 * A chave nunca sai do celular e não pode ser copiada nem lida, nem pelo próprio app.
 * Protege a senha do backup automático e a fila de avisos dos bancos.
 * Não pede digital nem senha, porque o lançamento automático grava com o app fechado.
 * Texto guardado sem o prefixo (de versões antigas) é lido como está.
 */
final class Cofre {
    static final String PREFIXO = "cofre1:";
    private static final String ALIAS = "sigillum_cofre_v1";

    private Cofre() { }

    private static synchronized SecretKey chave() throws Exception {
        KeyStore ks = KeyStore.getInstance("AndroidKeyStore");
        ks.load(null);
        Key k = ks.getKey(ALIAS, null);
        if (k instanceof SecretKey) return (SecretKey) k;
        KeyGenerator g = KeyGenerator.getInstance(KeyProperties.KEY_ALGORITHM_AES, "AndroidKeyStore");
        g.init(new KeyGenParameterSpec.Builder(ALIAS, KeyProperties.PURPOSE_ENCRYPT | KeyProperties.PURPOSE_DECRYPT)
            .setBlockModes(KeyProperties.BLOCK_MODE_GCM)
            .setEncryptionPaddings(KeyProperties.ENCRYPTION_PADDING_NONE)
            .setKeySize(256)
            .build());
        return g.generateKey();
    }

    static String cifrar(String texto) throws Exception {
        Cipher c = Cipher.getInstance("AES/GCM/NoPadding");
        c.init(Cipher.ENCRYPT_MODE, chave());
        byte[] iv = c.getIV();
        byte[] ct = c.doFinal(texto.getBytes(StandardCharsets.UTF_8));
        byte[] out = new byte[1 + iv.length + ct.length];
        out[0] = (byte) iv.length;
        System.arraycopy(iv, 0, out, 1, iv.length);
        System.arraycopy(ct, 0, out, 1 + iv.length, ct.length);
        return PREFIXO + Base64.encodeToString(out, Base64.NO_WRAP);
    }

    static String abrir(String guardado) throws Exception {
        if (guardado == null || !guardado.startsWith(PREFIXO)) return guardado;
        byte[] in = Base64.decode(guardado.substring(PREFIXO.length()), Base64.NO_WRAP);
        int n = in[0] & 0xff;
        Cipher c = Cipher.getInstance("AES/GCM/NoPadding");
        c.init(Cipher.DECRYPT_MODE, chave(), new GCMParameterSpec(128, in, 1, n));
        byte[] pt = c.doFinal(in, 1 + n, in.length - 1 - n);
        return new String(pt, StandardCharsets.UTF_8);
    }

    /** Cifra; se o cofre falhar neste aparelho, guarda como antes (sem perder nada). */
    static String guardar(String texto) {
        try { return cifrar(texto); } catch (Exception e) { return texto; }
    }
}
