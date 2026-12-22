package com.caiograton.meubolso;

import androidx.biometric.BiometricManager;
import androidx.biometric.BiometricPrompt;
import androidx.core.content.ContextCompat;
import androidx.fragment.app.FragmentActivity;
import com.getcapacitor.JSObject;
import com.getcapacitor.Plugin;
import com.getcapacitor.PluginCall;
import com.getcapacitor.PluginMethod;
import com.getcapacitor.annotation.CapacitorPlugin;
import java.util.concurrent.Executor;

/**
 * Bloqueio do app usando o bloqueio de tela do próprio aparelho:
 * digital, rosto, PIN, padrão ou senha, conforme o que a pessoa já usa.
 */
@CapacitorPlugin(name = "DeviceLock")
public class DeviceLockPlugin extends Plugin {

    private static final int AUTH =
        BiometricManager.Authenticators.BIOMETRIC_WEAK | BiometricManager.Authenticators.DEVICE_CREDENTIAL;

    @PluginMethod
    public void isAvailable(PluginCall call) {
        int r = BiometricManager.from(getContext()).canAuthenticate(AUTH);
        JSObject o = new JSObject();
        o.put("available", r == BiometricManager.BIOMETRIC_SUCCESS);
        o.put("code", r);
        /* backup do Android: a cópia só é cifrada com o bloqueio de tela do Android 9 em diante */
        android.app.KeyguardManager k = (android.app.KeyguardManager) getContext().getSystemService(android.content.Context.KEYGUARD_SERVICE);
        o.put("copia", android.os.Build.VERSION.SDK_INT >= 28 && k != null && k.isDeviceSecure());
        call.resolve(o);
    }

    @PluginMethod
    public void authenticate(final PluginCall call) {
        final FragmentActivity activity = getActivity();
        if (activity == null) {
            call.reject("Atividade indisponível");
            return;
        }
        final String title = call.getString("title", "Sigillum");
        final String subtitle = call.getString("subtitle", "Confirme sua identidade");
        activity.runOnUiThread(new Runnable() {
            @Override
            public void run() {
                try {
                    Executor executor = ContextCompat.getMainExecutor(activity);
                    BiometricPrompt prompt = new BiometricPrompt(activity, executor, new BiometricPrompt.AuthenticationCallback() {
                        @Override
                        public void onAuthenticationSucceeded(BiometricPrompt.AuthenticationResult result) {
                            JSObject o = new JSObject();
                            o.put("success", true);
                            call.resolve(o);
                        }

                        @Override
                        public void onAuthenticationError(int errorCode, CharSequence errString) {
                            call.reject(String.valueOf(errString), String.valueOf(errorCode));
                        }
                    });
                    BiometricPrompt.PromptInfo info = new BiometricPrompt.PromptInfo.Builder()
                        .setTitle(title)
                        .setSubtitle(subtitle)
                        .setAllowedAuthenticators(AUTH)
                        .build();
                    prompt.authenticate(info);
                } catch (Exception e) {
                    call.reject(String.valueOf(e.getMessage()));
                }
            }
        });
    }

    /**
     * Esconde a prévia do app na lista de apps recentes e impede capturas, gravações e o
     * compartilhamento da tela (FLAG_SECURE). "on" vale agora (a escolha "Bloquear prints da tela"
     * ou uma tela com segredo aberta); "keep" é só a escolha da pessoa, guardada para valer já
     * na próxima abertura, antes mesmo de a tela do app carregar.
     */
    @PluginMethod
    public void setSecure(final PluginCall call) {
        final boolean on = Boolean.TRUE.equals(call.getBoolean("on", false));
        final boolean keep = Boolean.TRUE.equals(call.getBoolean("keep", on));
        getContext().getSharedPreferences("mb_sec", android.content.Context.MODE_PRIVATE)
            .edit().putBoolean("secure", keep).apply();
        final android.app.Activity activity = getActivity();
        if (activity != null) {
            activity.runOnUiThread(new Runnable() {
                @Override
                public void run() {
                    if (on) {
                        activity.getWindow().setFlags(android.view.WindowManager.LayoutParams.FLAG_SECURE,
                            android.view.WindowManager.LayoutParams.FLAG_SECURE);
                    } else {
                        activity.getWindow().clearFlags(android.view.WindowManager.LayoutParams.FLAG_SECURE);
                    }
                }
            });
        }
        call.resolve();
    }

    /** Cofre do aparelho (Android Keystore): cifra um texto curto, como a senha do backup automático. */
    @PluginMethod
    public void cofreEnc(PluginCall call) {
        try {
            JSObject o = new JSObject();
            o.put("c", Cofre.cifrar(call.getString("t", "")));
            call.resolve(o);
        } catch (Exception e) {
            call.reject("cofre");
        }
    }

    /** Abre um texto cifrado pelo cofre deste aparelho. */
    @PluginMethod
    public void cofreDec(PluginCall call) {
        try {
            JSObject o = new JSObject();
            o.put("t", Cofre.abrir(call.getString("c", "")));
            call.resolve(o);
        } catch (Exception e) {
            call.reject("cofre");
        }
    }
}
