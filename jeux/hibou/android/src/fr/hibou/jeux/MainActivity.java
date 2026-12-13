package fr.hibou.jeux;

import android.app.Activity;
import android.graphics.Color;
import android.os.Bundle;
import android.speech.tts.TextToSpeech;
import android.speech.tts.UtteranceProgressListener;
import android.webkit.JavascriptInterface;
import android.webkit.WebChromeClient;
import android.webkit.WebSettings;
import android.webkit.WebView;
import java.util.Locale;

/** Affiche le jeu (assets/index.html) et prête la voix du téléphone au hibou. */
public class MainActivity extends Activity implements TextToSpeech.OnInitListener {
    private WebView web;
    private TextToSpeech tts;
    private volatile String status = "init";
    private int count = 0;

    @Override
    protected void onCreate(Bundle saved) {
        super.onCreate(saved);
        getWindow().setStatusBarColor(Color.parseColor("#7cc8f2"));
        web = new WebView(this);
        WebSettings s = web.getSettings();
        s.setJavaScriptEnabled(true);
        s.setDomStorageEnabled(true);
        s.setMediaPlaybackRequiresUserGesture(false);
        web.setWebChromeClient(new WebChromeClient());
        web.addJavascriptInterface(new Bridge(), "HibouTTS");
        setContentView(web);
        tts = new TextToSpeech(this, this);
        web.loadUrl("file:///android_asset/index.html");
    }

    @Override
    public void onInit(int st) {
        if (st != TextToSpeech.SUCCESS) { status = "absent"; return; }
        int r = tts.setLanguage(Locale.FRANCE);
        if (r < 0) r = tts.setLanguage(Locale.FRENCH);
        status = r >= 0 ? "ok" : "nofr";
        tts.setPitch(1.25f);
        tts.setSpeechRate(0.92f);
        tts.setOnUtteranceProgressListener(new UtteranceProgressListener() {
            @Override public void onStart(String id) { send("start"); }
            @Override public void onDone(String id) { send("end"); }
            @Override public void onError(String id) { send("error:moteur"); }
            @Override public void onStop(String id, boolean interrupted) { send("end"); }
        });
    }

    private void send(final String ev) {
        runOnUiThread(new Runnable() {
            @Override public void run() {
                web.evaluateJavascript("window.__tts&&window.__tts('" + ev + "')", null);
            }
        });
    }

    final class Bridge {
        @JavascriptInterface
        public void speak(String text) {
            if (tts != null && "ok".equals(status)) {
                tts.speak(text, TextToSpeech.QUEUE_FLUSH, null, "h" + (count++));
            } else {
                send("error:" + status);
            }
        }

        @JavascriptInterface
        public String status() { return status; }
    }

    @Override
    protected void onPause() {
        super.onPause();
        if (tts != null) tts.stop();
    }

    @Override
    protected void onDestroy() {
        if (tts != null) tts.shutdown();
        web.destroy();
        super.onDestroy();
    }
}
