#!/usr/bin/env bash
# Aplica as personalizações nativas ao projeto Android gerado pelo Capacitor.
set -euo pipefail

PKG_DIR="android/app/src/main/java/com/caiograton/meubolso"
test -d "$PKG_DIR" || { echo "Pasta $PKG_DIR não encontrada"; exit 1; }

# Backup do Android: só a pasta "copia" pode sair, e só cifrada com o bloqueio de tela. O app grava nela quando a pessoa liga em Backups.
# Antes do Android 9 a cópia não é cifrada: nada sai (a regra aponta para uma pasta que não existe).
MANIFEST="android/app/src/main/AndroidManifest.xml"
RES="android/app/src/main/res"
sed -i -e 's/ android:allowBackup="[a-z]*"//' -e 's|<application|<application android:allowBackup="true" android:dataExtractionRules="@xml/copia" android:fullBackupContent="@xml/copia_antiga"|' "$MANIFEST"
mkdir -p "$RES/xml" "$RES/xml-v28"
cat > "$RES/xml/copia.xml" <<'XML'
<?xml version="1.0" encoding="utf-8"?>
<data-extraction-rules>
    <cloud-backup disableIfNoEncryptionCapabilities="true"><include domain="file" path="copia/" /></cloud-backup>
    <device-transfer><include domain="file" path="copia/" /></device-transfer>
</data-extraction-rules>
XML
cat > "$RES/xml/copia_antiga.xml" <<'XML'
<?xml version="1.0" encoding="utf-8"?>
<full-backup-content><include domain="file" path="nada/" /></full-backup-content>
XML
cat > "$RES/xml-v28/copia_antiga.xml" <<'XML'
<?xml version="1.0" encoding="utf-8"?>
<full-backup-content><include domain="file" path="copia/" requireFlags="clientSideEncryption" /></full-backup-content>
XML
[ "$(grep -c 'android:allowBackup="true" android:dataExtractionRules="@xml/copia"' "$MANIFEST")" = 1 ] || { echo "Regras do backup do Android não aplicadas"; exit 1; }

cp native/DeviceLockPlugin.java "$PKG_DIR/DeviceLockPlugin.java"
cp native/Cofre.java "$PKG_DIR/Cofre.java"
cp native/VoiceEntryPlugin.java "$PKG_DIR/VoiceEntryPlugin.java"
cp native/FileSavePlugin.java "$PKG_DIR/FileSavePlugin.java"
cp native/SafeAreaPlugin.java "$PKG_DIR/SafeAreaPlugin.java"
cp native/PermsPlugin.java "$PKG_DIR/PermsPlugin.java"
cp native/NearbyPlugin.java "$PKG_DIR/NearbyPlugin.java"
cp native/QrScanPlugin.java "$PKG_DIR/QrScanPlugin.java"
cp native/AutoEntryPlugin.java "$PKG_DIR/AutoEntryPlugin.java"
cp native/Fila.java "$PKG_DIR/Fila.java"
cp native/HapticPlugin.java "$PKG_DIR/HapticPlugin.java"
cp native/QuickTileService.java "$PKG_DIR/QuickTileService.java"
cp native/NotifReaderService.java "$PKG_DIR/NotifReaderService.java"
cp native/InsetMath.java "$PKG_DIR/InsetMath.java"
cp native/ImeTracker.java "$PKG_DIR/ImeTracker.java"
cp native/widget/QuickWidgetPlugin.java "$PKG_DIR/QuickWidgetPlugin.java"
cp native/widget/QuickWidgetProvider.java "$PKG_DIR/QuickWidgetProvider.java"
cp native/widget/QuickWidgetConfigActivity.java "$PKG_DIR/QuickWidgetConfigActivity.java"

cat > "$PKG_DIR/MainActivity.java" <<'JAVA'
package com.caiograton.meubolso;

import android.graphics.Color;
import android.os.Build;
import android.os.Bundle;
import android.util.DisplayMetrics;
import android.view.Gravity;
import android.view.View;
import android.view.ViewGroup;
import android.view.WindowManager;
import android.widget.FrameLayout;
import androidx.core.graphics.Insets;
import androidx.core.view.ViewCompat;
import androidx.core.view.WindowCompat;
import androidx.core.view.WindowInsetsAnimationCompat;
import androidx.core.view.WindowInsetsCompat;
import androidx.core.view.WindowInsetsControllerCompat;
import com.getcapacitor.BridgeActivity;
import java.util.List;

public class MainActivity extends BridgeActivity {
    private static final int BORDO = 0xFF7B1F2A;
    private View top;
    private View bottom;
    private View content;
    private final ImeTracker imeTracker = new ImeTracker();

    @Override
    public void onCreate(Bundle savedInstanceState) {
        registerPlugin(DeviceLockPlugin.class);
        registerPlugin(SafeAreaPlugin.class);
        registerPlugin(QuickWidgetPlugin.class);
        registerPlugin(VoiceEntryPlugin.class);
        registerPlugin(FileSavePlugin.class);
        registerPlugin(PermsPlugin.class);
        registerPlugin(NearbyPlugin.class);
        registerPlugin(QrScanPlugin.class);
        registerPlugin(AutoEntryPlugin.class);
        registerPlugin(HapticPlugin.class);
        super.onCreate(savedInstanceState);
        if (getSharedPreferences("mb_sec", MODE_PRIVATE).getBoolean("secure", false)) {
            getWindow().setFlags(WindowManager.LayoutParams.FLAG_SECURE, WindowManager.LayoutParams.FLAG_SECURE);
        }
        // Reaberto pelos recentes: o Android repete o pedido antigo (widget, atalho); ignora.
        boolean hist = (getIntent().getFlags() & android.content.Intent.FLAG_ACTIVITY_LAUNCHED_FROM_HISTORY) != 0;
        if (!hist && QuickWidgetPlugin.ACTION_QUICK.equals(getIntent().getAction())) {
            QuickWidgetPlugin.pending = true;
        }
        if (!hist && QuickWidgetPlugin.ACTION_SHORT.equals(getIntent().getAction())) {
            QuickWidgetPlugin.shortTo = getIntent().getStringExtra("to");
        }

        WindowCompat.setDecorFitsSystemWindows(getWindow(), false);
        getWindow().setSoftInputMode(WindowManager.LayoutParams.SOFT_INPUT_ADJUST_RESIZE);
        // Abertura na cor do tema (pergaminho no claro, tinta no escuro): o tema
        // escolhido no app fica guardado aqui no aparelho; sem escolha, segue o
        // tema do celular. Nada de bordô antes da animação do selo.
        final int open = openColor();
        openCol = open;
        final boolean light = isLight(open);
        getWindow().setStatusBarColor(open);
        getWindow().setNavigationBarColor(open);
        getWindow().setBackgroundDrawable(new android.graphics.drawable.ColorDrawable(open));
        try { getBridge().getWebView().setBackgroundColor(open); } catch (Exception ignored) { }
        WindowInsetsControllerCompat wc = WindowCompat.getInsetsController(getWindow(), getWindow().getDecorView());
        wc.setAppearanceLightStatusBars(light);
        wc.setAppearanceLightNavigationBars(light);

        // As faixas das barras do Android são pintadas aqui (bordô em cima,
        // preto embaixo) e o app fica sempre entre elas e acima do teclado.
        final FrameLayout decor = (FrameLayout) getWindow().getDecorView();
        top = new View(this);
        top.setBackgroundColor(open);
        bottom = new View(this);
        bottom.setBackgroundColor(open);
        decor.addView(top, new FrameLayout.LayoutParams(ViewGroup.LayoutParams.MATCH_PARENT, 0, Gravity.TOP));
        decor.addView(bottom, new FrameLayout.LayoutParams(ViewGroup.LayoutParams.MATCH_PARENT, 0, Gravity.BOTTOM));

        content = findViewById(android.R.id.content);
        content.setBackgroundColor(open);
        // Plano B: se o app não avisar o fim da abertura, troca sozinho.
        content.postDelayed(this::endSplash, 6000);
        ViewCompat.setOnApplyWindowInsetsListener(content, (v, w) -> {
            v.post(this::applyInsets);
            return WindowInsetsCompat.CONSUMED;
        });
        // Antes de cada desenho: se o sistema já encolheu a janela por causa do
        // teclado, não somamos o teclado de novo (era o que deixava a tela cinza).
        // Se a margem mudou, este quadro não é desenhado: sem isso, ao fechar o teclado,
        // a janela crescia um quadro antes da margem e o cartão pulava para baixo e voltava.
        content.getViewTreeObserver().addOnPreDrawListener(() -> !applyInsets());
        // O app acompanha o teclado quadro a quadro (abre e fecha deslizando).
        ViewCompat.setWindowInsetsAnimationCallback(content,
                new WindowInsetsAnimationCompat.Callback(WindowInsetsAnimationCompat.Callback.DISPATCH_MODE_CONTINUE_ON_SUBTREE) {
            @Override
            public void onPrepare(WindowInsetsAnimationCompat animation) {
                imeTracker.onPrepare();
            }

            @Override
            public WindowInsetsCompat onProgress(WindowInsetsCompat insets, List<WindowInsetsAnimationCompat> running) {
                imeTracker.onProgress(insets.getInsets(WindowInsetsCompat.Type.ime()).bottom);
                applyInsets();
                return insets;
            }

            @Override
            public void onEnd(WindowInsetsAnimationCompat animation) {
                imeTracker.onEnd();
                applyInsets();
            }
        });
        ViewCompat.requestApplyInsets(content);
    }

    @Override
    protected void onNewIntent(android.content.Intent intent) {
        super.onNewIntent(intent);
        setIntent(intent);
        if (intent != null && QuickWidgetPlugin.ACTION_QUICK.equals(intent.getAction())) {
            QuickWidgetPlugin.pending = true;
            try {
                getBridge().getWebView().post(() -> getBridge().getWebView().evaluateJavascript(
                        "window.dispatchEvent(new Event('mbquick'))", null));
            } catch (Exception ignored) { }
        }
        if (intent != null && QuickWidgetPlugin.ACTION_SHORT.equals(intent.getAction())) {
            QuickWidgetPlugin.shortTo = intent.getStringExtra("to");
            try {
                getBridge().getWebView().post(() -> getBridge().getWebView().evaluateJavascript(
                        "window.dispatchEvent(new Event('mbshort'))", null));
            } catch (Exception ignored) { }
        }
    }

    private boolean splashEnded = false;
    private int openCol = 0xFFF5F3EF;

    /** Cor da abertura: a última cor de fundo do app (gravada pelo SafeArea) ou o tema do celular. */
    private int openColor() {
        String c = getSharedPreferences("mb_ui", MODE_PRIVATE).getString("bg", null);
        if (c != null) {
            try { return Color.parseColor(c); } catch (Exception ignored) { }
        }
        int night = getResources().getConfiguration().uiMode & android.content.res.Configuration.UI_MODE_NIGHT_MASK;
        return night == android.content.res.Configuration.UI_MODE_NIGHT_YES ? 0xFF1E1416 : 0xFFF5F3EF;
    }

    private static boolean isLight(int c) {
        return (Color.red(c) * 299 + Color.green(c) * 587 + Color.blue(c) * 114) / 1000 > 140;
    }

    /** Fim da animação do selo: barra de cima vai para o bordô (junto do cabeçalho) e a de
     *  baixo para o preto, num degradê de "ms" milissegundos, no mesmo ritmo em que o app
     *  aparece por trás da abertura. */
    public void endSplash() { endSplash(0); }

    public void endSplash(final int ms) {
        runOnUiThread(() -> {
            if (splashEnded) return;
            splashEnded = true;
            final int from = openCol;
            final boolean wasLight = isLight(from);
            final WindowInsetsControllerCompat c = WindowCompat.getInsetsController(getWindow(), getWindow().getDecorView());
            if (ms <= 0) {
                paintBars(BORDO, Color.BLACK);
                c.setAppearanceLightStatusBars(false);
                c.setAppearanceLightNavigationBars(false);
            } else {
                final android.animation.ArgbEvaluator ev = new android.animation.ArgbEvaluator();
                android.animation.ValueAnimator va = android.animation.ValueAnimator.ofFloat(0f, 1f);
                va.setDuration(ms);
                va.setInterpolator(new android.view.animation.AccelerateDecelerateInterpolator());
                va.addUpdateListener(an -> {
                    float f = (float) an.getAnimatedValue();
                    paintBars((int) ev.evaluate(f, from, BORDO), (int) ev.evaluate(f, from, Color.BLACK));
                    if (wasLight && f >= 0.5f) {
                        c.setAppearanceLightStatusBars(false);
                        c.setAppearanceLightNavigationBars(false);
                    }
                });
                va.start();
                if (!wasLight) {
                    c.setAppearanceLightStatusBars(false);
                    c.setAppearanceLightNavigationBars(false);
                }
            }
            // v0276: fundo por trás do app na cor do app (antes era preto e piscava com o teclado).
            SafeAreaPlugin.splashDone = true;
            final int under = SafeAreaPlugin.LAST != null ? SafeAreaPlugin.LAST : Color.BLACK;
            getWindow().setBackgroundDrawable(new android.graphics.drawable.ColorDrawable(under));
            if (content != null) content.setBackgroundColor(under);
        });
    }

    private void paintBars(int topColor, int bottomColor) {
        getWindow().setStatusBarColor(topColor);
        getWindow().setNavigationBarColor(bottomColor);
        if (top != null) top.setBackgroundColor(topColor);
        if (bottom != null) bottom.setBackgroundColor(bottomColor);
    }

    private int screenHeight() {
        if (Build.VERSION.SDK_INT >= 30) {
            return getWindowManager().getMaximumWindowMetrics().getBounds().height();
        }
        DisplayMetrics m = new DisplayMetrics();
        getWindowManager().getDefaultDisplay().getRealMetrics(m);
        return m.heightPixels;
    }

    private static void setHeight(View v, int h) {
        ViewGroup.LayoutParams lp = v.getLayoutParams();
        if (lp.height != h) {
            lp.height = h;
            v.setLayoutParams(lp);
        }
    }

    /** Ajusta as margens; devolve se a margem do app mudou. */
    private boolean applyInsets() {
        if (content == null) return false;
        WindowInsetsCompat w = ViewCompat.getRootWindowInsets(content);
        if (w == null) return false;
        Insets sys = w.getInsets(WindowInsetsCompat.Type.systemBars() | WindowInsetsCompat.Type.displayCutout());
        int systemIme = w.isVisible(WindowInsetsCompat.Type.ime()) ? w.getInsets(WindowInsetsCompat.Type.ime()).bottom : 0;
        int imeBottom = imeTracker.effective(systemIme);
        boolean imeVisible = imeBottom > 0;
        int[] loc = new int[2];
        content.getLocationOnScreen(loc);
        int bp = InsetMath.bottomPad(screenHeight(), loc[1] + content.getHeight(), sys.bottom, imeBottom);
        int tp = InsetMath.topPad(loc[1], sys.top);
        boolean changed = content.getPaddingLeft() != sys.left || content.getPaddingTop() != tp
                || content.getPaddingRight() != sys.right || content.getPaddingBottom() != bp;
        if (changed) content.setPadding(sys.left, tp, sys.right, bp);
        setHeight(top, sys.top);
        setHeight(bottom, InsetMath.bottomBarHeight(imeVisible, sys.bottom));
        // O sistema já encolheu a janela para o teclado: a faixa preta subiria junto e apareceria no meio da tela.
        bottom.setVisibility(loc[1] + content.getHeight() > screenHeight() - sys.bottom ? View.VISIBLE : View.INVISIBLE);
        return changed;
    }
}
JAVA

GRADLE="android/app/build.gradle"
test -f "$GRADLE" || { echo "$GRADLE não encontrado"; exit 1; }
sed -i '0,/^dependencies {/s//dependencies {\n    implementation "androidx.biometric:biometric:1.1.0"/' "$GRADLE"
grep -q "androidx.biometric:biometric" "$GRADLE" || { echo "Não foi possível adicionar a dependência de biometria"; exit 1; }
# Conectividade: troca por perto (Nearby Connections) e leitor de QR do Google Play Services.
sed -i '0,/^dependencies {/s//dependencies {\n    implementation "com.google.android.gms:play-services-nearby:19.3.0"\n    implementation "com.google.android.gms:play-services-code-scanner:16.1.0"/' "$GRADLE"
grep -q "play-services-nearby" "$GRADLE" || { echo "Não foi possível adicionar a dependência do Nearby"; exit 1; }
grep -q "play-services-code-scanner" "$GRADLE" || { echo "Não foi possível adicionar o leitor de QR"; exit 1; }
# Janela de avaliação da Google Play dentro do app
grep -q "com.google.android.play:review" "$GRADLE" || sed -i '0,/^dependencies {/s//dependencies {\n    implementation "com.google.android.play:review:2.0.2"/' "$GRADLE"
grep -q "com.google.android.play:review" "$GRADLE" || { echo "Não foi possível adicionar a avaliação da Play"; exit 1; }

MANIFEST="android/app/src/main/AndroidManifest.xml"
if ! grep -q "USE_BIOMETRIC" "$MANIFEST"; then
  sed -i '0,/<application/s//<uses-permission android:name="android.permission.USE_BIOMETRIC" \/>\n    <application/' "$MANIFEST"
fi
grep -q "USE_BIOMETRIC" "$MANIFEST" || { echo "Não foi possível adicionar a permissão"; exit 1; }
# Sem permissão de câmera: o QR usa o leitor da Google (Play services) e a foto do perfil
# abre o app de câmera do próprio celular, que devolve só a foto. A linha "remove" garante
# que nenhuma biblioteca traga a permissão de volta.
grep -q 'xmlns:tools=' "$MANIFEST" || sed -i '0,/<manifest /s//<manifest xmlns:tools="http:\/\/schemas.android.com\/tools" /' "$MANIFEST"
if ! grep -q 'android.permission.CAMERA" tools:node="remove"' "$MANIFEST"; then
  sed -i '0,/<application/s//<uses-permission android:name="android.permission.CAMERA" tools:node="remove" \/>\n    <application/' "$MANIFEST"
fi
grep -q 'android.permission.CAMERA" tools:node="remove"' "$MANIFEST" || { echo "Não foi possível retirar a permissão da câmera"; exit 1; }
grep -q 'xmlns:tools=' "$MANIFEST" || { echo "Falta o espaço de nomes tools no manifesto"; exit 1; }
# Microfone, só para o lançamento por voz (reconhecimento no aparelho, sem internet).
if ! grep -q "android.permission.RECORD_AUDIO" "$MANIFEST"; then
  sed -i '0,/<application/s//<uses-permission android:name="android.permission.RECORD_AUDIO" \/>\n    <uses-feature android:name="android.hardware.microphone" android:required="false" \/>\n    <queries>\n        <intent>\n            <action android:name="android.speech.RecognitionService" \/>\n        <\/intent>\n    <\/queries>\n    <application/' "$MANIFEST"
fi
grep -q "android.permission.RECORD_AUDIO" "$MANIFEST" || { echo "Não foi possível adicionar a permissão do microfone"; exit 1; }
if ! grep -q "WRITE_EXTERNAL_STORAGE" "$MANIFEST"; then
  sed -i '0,/<application/s//<uses-permission android:name="android.permission.WRITE_EXTERNAL_STORAGE" android:maxSdkVersion="28" \/>\n    <application/' "$MANIFEST"
fi
grep -q "WRITE_EXTERNAL_STORAGE" "$MANIFEST" || { echo "Não foi possível adicionar a permissão de gravação"; exit 1; }
grep -q "android.speech.RecognitionService" "$MANIFEST" || { echo "Não foi possível declarar o serviço de voz"; exit 1; }
if ! grep -q "android.permission.POST_NOTIFICATIONS" "$MANIFEST"; then
  sed -i '0,/<application/s//<uses-permission android:name="android.permission.POST_NOTIFICATIONS" \/>\n    <application/' "$MANIFEST"
fi
grep -q "android.permission.POST_NOTIFICATIONS" "$MANIFEST" || { echo "Não foi possível adicionar a permissão de notificações"; exit 1; }
# Troca por perto: Bluetooth e Wi-Fi direto (Android 12+ pede "Dispositivos próximos"; até o 12, a localização).
if ! grep -q "android.permission.BLUETOOTH_ADVERTISE" "$MANIFEST"; then
  sed -i '0,/<application/s//<uses-permission android:name="android.permission.BLUETOOTH" android:maxSdkVersion="30" \/>\n    <uses-permission android:name="android.permission.BLUETOOTH_ADMIN" android:maxSdkVersion="30" \/>\n    <uses-permission android:name="android.permission.BLUETOOTH_SCAN" \/>\n    <uses-permission android:name="android.permission.BLUETOOTH_ADVERTISE" \/>\n    <uses-permission android:name="android.permission.BLUETOOTH_CONNECT" \/>\n    <uses-permission android:name="android.permission.ACCESS_WIFI_STATE" \/>\n    <uses-permission android:name="android.permission.CHANGE_WIFI_STATE" \/>\n    <uses-permission android:name="android.permission.NEARBY_WIFI_DEVICES" \/>\n    <uses-permission android:name="android.permission.ACCESS_COARSE_LOCATION" android:maxSdkVersion="32" \/>\n    <uses-permission android:name="android.permission.ACCESS_FINE_LOCATION" android:maxSdkVersion="32" \/>\n    <application/' "$MANIFEST"
fi
grep -q "android.permission.BLUETOOTH_ADVERTISE" "$MANIFEST" || { echo "Não foi possível adicionar as permissões da troca por perto"; exit 1; }
# Lançamento automático (Plus): leitor de avisos dos apps escolhidos e a lista de apps de banco que o app pode reconhecer.
if ! grep -q "NotifReaderService" "$MANIFEST"; then
  sed -i '0,/<\/application>/s//    <service android:name="com.caiograton.meubolso.NotifReaderService" android:label="Sigillum · Lançamento automático" android:permission="android.permission.BIND_NOTIFICATION_LISTENER_SERVICE" android:exported="false">\n            <intent-filter>\n                <action android:name="android.service.notification.NotificationListenerService" \/>\n            <\/intent-filter>\n        <\/service>\n    <\/application>/' "$MANIFEST"
  sed -i '0,/<application/s//<queries>\n        <package android:name="com.google.android.apps.walletnfcrel" \/>\n        <package android:name="com.revolut.revolut" \/>\n        <package android:name="com.samsung.android.spay" \/>\n        <package android:name="com.aib.mobilebanking" \/>\n        <package android:name="com.bankofireland.mobilebanking" \/>\n        <package android:name="de.number26.android" \/>\n        <package android:name="com.transferwise.android" \/>\n        <package android:name="com.bunq.android" \/>\n        <package android:name="co.uk.getmondo" \/>\n        <package android:name="com.paypal.android.p2pmobile" \/>\n        <package android:name="com.nu.production" \/>\n        <package android:name="com.itau" \/>\n        <package android:name="br.com.intermedium" \/>\n        <package android:name="com.c6bank.app" \/>\n        <package android:name="com.bradesco" \/>\n        <package android:name="com.santander.app" \/>\n        <package android:name="br.com.bb.android" \/>\n        <package android:name="br.com.gabba.Caixa" \/>\n        <package android:name="com.mercadopago.wallet" \/>\n        <package android:name="com.picpay" \/>\n    <\/queries>\n    <application/' "$MANIFEST"
fi
grep -q "NotifReaderService" "$MANIFEST" || { echo "Não foi possível registrar o leitor de avisos"; exit 1; }
grep -q "com.revolut.revolut" "$MANIFEST" || { echo "Não foi possível declarar os apps de banco"; exit 1; }
if ! grep -q "com.google.mlkit.vision.DEPENDENCIES" "$MANIFEST"; then
  sed -i '0,/<\/application>/s//    <meta-data android:name="com.google.mlkit.vision.DEPENDENCIES" android:value="barcode_ui" \/>\n    <\/application>/' "$MANIFEST"
fi

# Abertura sem piscada: a tela inicial do Android (inclusive a do Android 12+)
# já nasce na cor do pergaminho (ou tinta, no modo escuro), sem ícone, e emenda
# direto na animação do selo.
RES="android/app/src/main/res"
mkdir -p "$RES/values" "$RES/values-v31" "$RES/drawable"
# Ícone pequeno das notificações (selo em silhueta, branco; o Android pinta).
cat > "$RES/drawable/ic_stat_sigillum.xml" <<'XML'
<vector xmlns:android="http://schemas.android.com/apk/res/android" android:width="24dp" android:height="24dp" android:viewportWidth="24" android:viewportHeight="24">
    <path android:fillColor="#FFFFFFFF" android:fillType="evenOdd" android:pathData="M12,1.5l2.1,1.6 2.6,-0.3 1.1,2.4 2.4,1.1 -0.3,2.6 1.6,2.1 -1.6,2.1 0.3,2.6 -2.4,1.1 -1.1,2.4 -2.6,-0.3 -2.1,1.6 -2.1,-1.6 -2.6,0.3 -1.1,-2.4 -2.4,-1.1 0.3,-2.6 -1.6,-2.1 1.6,-2.1 -0.3,-2.6 2.4,-1.1 1.1,-2.4 2.6,0.3z M12,6.2a5.8,5.8 0,1 0,0.01 0z M12,8.2a3.8,3.8 0,1 1,-0.01 0z"/>
</vector>
XML
cat > "$RES/values/meubolso_cores.xml" <<'XML'
<?xml version="1.0" encoding="utf-8"?>
<resources>
    <color name="mb_bordo">#7B1F2A</color>
    <color name="mb_abertura">#F5F3EF</color>
</resources>
XML
mkdir -p "$RES/values-night"
cat > "$RES/values-night/sigillum_cores.xml" <<'XML'
<?xml version="1.0" encoding="utf-8"?>
<resources>
    <color name="mb_abertura">#1E1416</color>
</resources>
XML
cat > "$RES/drawable/splash_vazio.xml" <<'XML'
<?xml version="1.0" encoding="utf-8"?>
<shape xmlns:android="http://schemas.android.com/apk/res/android" android:shape="rectangle">
    <solid android:color="@android:color/transparent" />
    <size android:width="108dp" android:height="108dp" />
</shape>
XML
cat > "$RES/values/styles.xml" <<'XML'
<?xml version="1.0" encoding="utf-8"?>
<resources>
    <style name="AppTheme" parent="Theme.AppCompat.Light.DarkActionBar">
        <item name="colorPrimary">@color/mb_bordo</item>
        <item name="colorPrimaryDark">@color/mb_bordo</item>
        <item name="colorAccent">@color/mb_bordo</item>
    </style>
    <style name="AppTheme.NoActionBar" parent="Theme.AppCompat.DayNight.NoActionBar">
        <item name="windowActionBar">false</item>
        <item name="windowNoTitle">true</item>
        <item name="android:background">@null</item>
        <item name="android:windowBackground">@color/mb_abertura</item>
        <item name="android:statusBarColor">@color/mb_bordo</item>
    </style>
    <style name="AppTheme.NoActionBarLaunch" parent="Theme.SplashScreen">
        <item name="android:background">@color/mb_abertura</item>
        <item name="android:windowBackground">@color/mb_abertura</item>
        <item name="android:statusBarColor">@color/mb_bordo</item>
        <item name="windowSplashScreenBackground">@color/mb_abertura</item>
        <item name="windowSplashScreenAnimatedIcon">@drawable/splash_vazio</item>
        <item name="postSplashScreenTheme">@style/AppTheme.NoActionBar</item>
    </style>
</resources>
XML
cat > "$RES/values-v31/styles.xml" <<'XML'
<?xml version="1.0" encoding="utf-8"?>
<resources>
    <style name="AppTheme.NoActionBarLaunch" parent="Theme.SplashScreen">
        <item name="android:background">@color/mb_abertura</item>
        <item name="android:windowBackground">@color/mb_abertura</item>
        <item name="android:statusBarColor">@color/mb_bordo</item>
        <item name="windowSplashScreenBackground">@color/mb_abertura</item>
        <item name="windowSplashScreenAnimatedIcon">@drawable/splash_vazio</item>
        <item name="postSplashScreenTheme">@style/AppTheme.NoActionBar</item>
        <item name="android:windowSplashScreenBackground">@color/mb_abertura</item>
        <item name="android:windowSplashScreenAnimatedIcon">@drawable/splash_vazio</item>
    </style>
</resources>
XML

# Widget "Lançamento rápido" (barra bordô na tela inicial)
mkdir -p "$RES/layout" "$RES/xml" "$RES/drawable-nodpi"
cp native/widget/mb_widget_quick.xml "$RES/layout/mb_widget_quick.xml"
cp native/widget/mb_widget_bg.xml "$RES/drawable/mb_widget_bg.xml"
cp native/widget/mb_widget_bg_light.xml "$RES/drawable/mb_widget_bg_light.xml"
cp native/widget/mb_wprev_light.png native/widget/mb_wprev_dark.png native/widget/mb_wprev_app.png "$RES/drawable-nodpi/"
cp native/widget/mb_widget_btn.xml "$RES/drawable/mb_widget_btn.xml"
cp native/widget/mb_widget_info.xml "$RES/xml/mb_widget_info.xml"
cp native/widget/mb_widget_glyph.png "$RES/drawable-nodpi/mb_widget_glyph.png"
cp native/widget/mb_widget_glyph_hide.png "$RES/drawable-nodpi/mb_widget_glyph_hide.png"
if ! grep -q "QuickWidgetProvider" "$MANIFEST"; then
  sed -i '0,/<\/application>/s//    <receiver android:name="com.caiograton.meubolso.QuickWidgetProvider" android:exported="true" android:label="Sigillum">\n            <intent-filter>\n                <action android:name="android.appwidget.action.APPWIDGET_UPDATE" \/>\n                <action android:name="android.intent.action.DATE_CHANGED" \/>\n                <action android:name="android.intent.action.TIME_SET" \/>\n                <action android:name="android.intent.action.TIMEZONE_CHANGED" \/>\n            <\/intent-filter>\n            <meta-data android:name="android.appwidget.provider" android:resource="@xml\/mb_widget_info" \/>\n        <\/receiver>\n    <\/application>/' "$MANIFEST"
fi
grep -q "QuickWidgetProvider" "$MANIFEST" || { echo "Não foi possível registrar o widget"; exit 1; }
# Tela de escolha do fundo do widget (abre ao adicionar e em "Configurar")
if ! grep -q "QuickWidgetConfigActivity" "$MANIFEST"; then
  sed -i '0,/<\/application>/s//    <activity android:name="com.caiograton.meubolso.QuickWidgetConfigActivity" android:exported="true" android:label="Sigillum" android:theme="@style\/AppTheme.NoActionBar">\n            <intent-filter>\n                <action android:name="android.appwidget.action.APPWIDGET_CONFIGURE" \/>\n            <\/intent-filter>\n        <\/activity>\n    <\/application>/' "$MANIFEST"
fi
grep -q "QuickWidgetConfigActivity" "$MANIFEST" || { echo "Não foi possível registrar a tela do widget"; exit 1; }
# Backup do Sigillum: tocar no arquivo (WhatsApp, Drive, Arquivos) ou compartilhar para o app abre a janela da senha.
# Tipo próprio do backup e "arquivo genérico", que é como muitos apps entregam o .sgl.
# Foto e PDF só por Compartilhar: o app pergunta se é comprovante, nota de imóvel ou extrato.
grep -q "vnd.sigillum.backup" "$MANIFEST" || perl -0pi -e 's#(<category android:name="android.intent.category.LAUNCHER" />\s*</intent-filter>)#$1\n            <intent-filter>\n                <action android:name="android.intent.action.VIEW" />\n                <action android:name="android.intent.action.SEND" />\n                <category android:name="android.intent.category.DEFAULT" />\n                <data android:mimeType="application/vnd.sigillum.backup" />\n                <data android:mimeType="application/vnd.stardivision.writer-global" />\n                <data android:mimeType="application/octet-stream" />\n            </intent-filter>\n            <intent-filter>\n                <action android:name="android.intent.action.SEND" />\n                <category android:name="android.intent.category.DEFAULT" />\n                <data android:mimeType="application/pdf" />\n                <data android:mimeType="image/*" />\n            </intent-filter>#' "$MANIFEST"
grep -q "vnd.sigillum.backup" "$MANIFEST" || { echo "Não foi possível registrar a abertura do backup"; exit 1; }
# O app fica sempre em pé (retrato), no celular e na tela do widget
grep -q 'screenOrientation="portrait"' "$MANIFEST" || sed -i -E 's/(android:name="[^"]*MainActivity")/\1 android:screenOrientation="portrait"/' "$MANIFEST"
sed -i -E 's/(android:name="com\.caiograton\.meubolso\.QuickWidgetConfigActivity")( android:exported)/\1 android:screenOrientation="portrait"\2/' "$MANIFEST"
[ "$(grep -c 'screenOrientation="portrait"' "$MANIFEST")" -ge 2 ] || { echo "Não foi possível travar a tela em pé"; exit 1; }

# Atalhos ao segurar o ícone (Novo lançamento, Lançamento rápido, Cartões, Metas)
# e o botão "Lançamento rápido" na cortina do Android (Configurações rápidas).
mkdir -p "$RES/xml" "$RES/drawable"
cat > "$RES/drawable/mb_sc_add.xml" <<'XML'
<vector xmlns:android="http://schemas.android.com/apk/res/android" android:width="48dp" android:height="48dp" android:viewportWidth="48" android:viewportHeight="48">
    <path android:fillColor="#7B1F2A" android:pathData="M24,0a24,24 0,1 1,0 48a24,24 0,1 1,0 -48z"/>
    <path android:strokeColor="#FFFFFFFF" android:strokeWidth="3.4" android:strokeLineCap="round" android:pathData="M24,15v18M15,24h18"/>
</vector>
XML
cat > "$RES/drawable/mb_sc_bolt.xml" <<'XML'
<vector xmlns:android="http://schemas.android.com/apk/res/android" android:width="48dp" android:height="48dp" android:viewportWidth="48" android:viewportHeight="48">
    <path android:fillColor="#7B1F2A" android:pathData="M24,0a24,24 0,1 1,0 48a24,24 0,1 1,0 -48z"/>
    <path android:fillColor="#FFE9C97A" android:pathData="M26.5,12l-10,14h7l-2,10 10,-14h-7z"/>
</vector>
XML
cat > "$RES/drawable/mb_sc_card.xml" <<'XML'
<vector xmlns:android="http://schemas.android.com/apk/res/android" android:width="48dp" android:height="48dp" android:viewportWidth="48" android:viewportHeight="48">
    <path android:fillColor="#7B1F2A" android:pathData="M24,0a24,24 0,1 1,0 48a24,24 0,1 1,0 -48z"/>
    <path android:strokeColor="#FFFFFFFF" android:strokeWidth="2.6" android:strokeLineJoin="round" android:pathData="M13,16h22a2,2 0,0 1,2 2v12a2,2 0,0 1,-2 2h-22a2,2 0,0 1,-2 -2v-12a2,2 0,0 1,2 -2zM11,21h26"/>
</vector>
XML
cat > "$RES/drawable/mb_sc_goal.xml" <<'XML'
<vector xmlns:android="http://schemas.android.com/apk/res/android" android:width="48dp" android:height="48dp" android:viewportWidth="48" android:viewportHeight="48">
    <path android:fillColor="#7B1F2A" android:pathData="M24,0a24,24 0,1 1,0 48a24,24 0,1 1,0 -48z"/>
    <path android:strokeColor="#FFFFFFFF" android:strokeWidth="2.6" android:pathData="M24,13a11,11 0,1 1,0 22a11,11 0,1 1,0 -22zM24,19a5,5 0,1 1,0 10a5,5 0,1 1,0 -10z"/>
</vector>
XML
cat > "$RES/drawable/mb_tile.xml" <<'XML'
<vector xmlns:android="http://schemas.android.com/apk/res/android" android:width="24dp" android:height="24dp" android:viewportWidth="24" android:viewportHeight="24">
    <path android:fillColor="#FFFFFFFF" android:pathData="M13.2,2l-7,10.5h5l-1.4,9.5 8,-11.5h-5.2z"/>
</vector>
XML
cat > "$RES/xml/mb_shortcuts.xml" <<'XML'
<?xml version="1.0" encoding="utf-8"?>
<shortcuts xmlns:android="http://schemas.android.com/apk/res/android">
    <shortcut android:shortcutId="novo" android:enabled="true" android:icon="@drawable/mb_sc_add" android:shortcutShortLabel="@string/mb_sc_new">
        <intent android:action="com.caiograton.meubolso.SHORT" android:targetPackage="com.caiograton.meubolso" android:targetClass="com.caiograton.meubolso.MainActivity">
            <extra android:name="to" android:value="new" />
        </intent>
    </shortcut>
    <shortcut android:shortcutId="rapido" android:enabled="true" android:icon="@drawable/mb_sc_bolt" android:shortcutShortLabel="@string/mb_sc_quick">
        <intent android:action="com.caiograton.meubolso.QUICK" android:targetPackage="com.caiograton.meubolso" android:targetClass="com.caiograton.meubolso.MainActivity" />
    </shortcut>
    <shortcut android:shortcutId="cartoes" android:enabled="true" android:icon="@drawable/mb_sc_card" android:shortcutShortLabel="@string/mb_sc_cards">
        <intent android:action="com.caiograton.meubolso.SHORT" android:targetPackage="com.caiograton.meubolso" android:targetClass="com.caiograton.meubolso.MainActivity">
            <extra android:name="to" android:value="cards" />
        </intent>
    </shortcut>
    <shortcut android:shortcutId="metas" android:enabled="true" android:icon="@drawable/mb_sc_goal" android:shortcutShortLabel="@string/mb_sc_goals">
        <intent android:action="com.caiograton.meubolso.SHORT" android:targetPackage="com.caiograton.meubolso" android:targetClass="com.caiograton.meubolso.MainActivity">
            <extra android:name="to" android:value="goals" />
        </intent>
    </shortcut>
</shortcuts>
XML
mbstr() { mkdir -p "$RES/$1"; cat > "$RES/$1/mb_atalhos.xml" <<XML
<?xml version="1.0" encoding="utf-8"?>
<resources>
    <string name="mb_sc_new">$2</string>
    <string name="mb_sc_quick">$3</string>
    <string name="mb_sc_cards">$4</string>
    <string name="mb_sc_goals">$5</string>
</resources>
XML
}
mbstr values "New entry" "Quick entry" "Cards" "Goals"
mbstr values-pt "Novo lançamento" "Lançamento rápido" "Cartões" "Metas"
mbstr values-es "Nuevo movimiento" "Movimiento rápido" "Tarjetas" "Metas"
mbstr values-ja "新しい記録" "クイック記録" "カード" "目標"
mbstr values-de "Neue Buchung" "Schnellbuchung" "Karten" "Ziele"
mbstr values-fr "Nouvelle opération" "Saisie rapide" "Cartes" "Objectifs"
mbstr values-pl "Nowy wpis" "Szybki wpis" "Karty" "Cele"
mbstr values-it "Nuovo movimento" "Movimento rapido" "Carte" "Obiettivi"
grep -q "android.app.shortcuts" "$MANIFEST" || sed -i '0,/<\/activity>/s//    <meta-data android:name="android.app.shortcuts" android:resource="@xml\/mb_shortcuts" \/>\n        <\/activity>/' "$MANIFEST"
grep -q "android.app.shortcuts" "$MANIFEST" || { echo "Não foi possível registrar os atalhos do ícone"; exit 1; }
if ! grep -q "QuickTileService" "$MANIFEST"; then
  sed -i '0,/<\/application>/s//    <service android:name="com.caiograton.meubolso.QuickTileService" android:exported="true" android:label="@string\/mb_sc_quick" android:icon="@drawable\/mb_tile" android:permission="android.permission.BIND_QUICK_SETTINGS_TILE">\n            <intent-filter>\n                <action android:name="android.service.quicksettings.action.QS_TILE" \/>\n            <\/intent-filter>\n        <\/service>\n    <\/application>/' "$MANIFEST"
fi
grep -q "QuickTileService" "$MANIFEST" || { echo "Não foi possível registrar o botão da cortina"; exit 1; }

echo "Personalizações nativas aplicadas."
