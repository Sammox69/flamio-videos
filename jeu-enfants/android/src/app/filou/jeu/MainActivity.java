package app.filou.jeu;

import android.app.Activity;
import android.media.AudioManager;
import android.os.Bundle;
import android.speech.tts.TextToSpeech;
import android.speech.tts.UtteranceProgressListener;
import android.speech.tts.Voice;
import android.view.WindowManager;
import android.view.ViewGroup;
import android.webkit.JavascriptInterface;
import android.webkit.RenderProcessGoneDetail;
import android.webkit.WebSettings;
import android.webkit.WebView;
import android.webkit.WebViewClient;
import java.util.ArrayList;
import java.util.Collections;
import java.util.List;
import java.util.Locale;
import java.util.Set;
import org.json.JSONArray;
import org.json.JSONObject;

/** Affiche le jeu et prête à la page la synthèse vocale d'Android (absente de WebView). */
public class MainActivity extends Activity {
    private WebView web;
    private TextToSpeech tts;
    private boolean pret, francais;
    private String[] attente;           // phrase demandée avant que la voix soit prête

    @Override protected void onCreate(Bundle b) {
        super.onCreate(b);
        setVolumeControlStream(AudioManager.STREAM_MUSIC);
        getWindow().addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);
        web = new WebView(this);
        web.setBackgroundColor(0xFF5CC3E8);
        web.setOverScrollMode(WebView.OVER_SCROLL_NEVER);
        WebSettings s = web.getSettings();
        s.setJavaScriptEnabled(true);
        s.setDomStorageEnabled(true);
        s.setMediaPlaybackRequiresUserGesture(false);
        s.setTextZoom(100);
        web.setWebViewClient(new WebViewClient() {
            /** Android peut arrêter le moteur d'affichage (mémoire) : on relance le jeu au lieu de planter. */
            @Override public boolean onRenderProcessGone(WebView v, RenderProcessGoneDetail d) {
                if (v == web) { fermerPage(); if (!isFinishing()) recreate(); }
                return true;
            }
        });
        web.addJavascriptInterface(new Pont(), "Natif");
        setContentView(web);
        web.loadUrl("file:///android_asset/index.html");
        tts = new TextToSpeech(this, etat -> runOnUiThread(() -> voixPrete(etat)));
    }

    private void voixPrete(int etat) {
        if (tts == null) return;
        pret = true;
        francais = etat == TextToSpeech.SUCCESS && tts.setLanguage(Locale.FRANCE) >= TextToSpeech.LANG_AVAILABLE;
        if (francais) tts.setOnUtteranceProgressListener(new Suivi());
        js("window.voixNatives&&voixNatives()");
        if (attente != null) { String[] a = attente; attente = null; dire(a[0], a[1], a[2]); }
    }

    private void dire(String id, String texte, String voix) {
        if (tts == null) return;
        if (!pret) { attente = new String[]{id, texte, voix}; return; }
        if (!francais) { evenement(id, "error"); return; }
        Voice v = null;
        if (!voix.isEmpty()) for (Voice x : voixFrancaises()) if (x.getName().equals(voix)) v = x;
        if (v != null) tts.setVoice(v); else tts.setLanguage(Locale.FRANCE);
        tts.setSpeechRate(.88f);
        tts.setPitch(1.12f);
        if (tts.speak(texte, TextToSpeech.QUEUE_FLUSH, null, id) != TextToSpeech.SUCCESS) evenement(id, "error");
    }

    private List<Voice> voixFrancaises() {
        List<Voice> r = new ArrayList<>();
        try {
            Set<Voice> toutes = tts.getVoices();
            if (toutes != null) for (Voice v : toutes)
                if ("fr".equals(v.getLocale().getLanguage()) && !v.isNetworkConnectionRequired()
                        && !v.getFeatures().contains(TextToSpeech.Engine.KEY_FEATURE_NOT_INSTALLED)) r.add(v);
        } catch (RuntimeException e) { /* certains moteurs ne savent pas lister leurs voix */ }
        Collections.sort(r, (x, y) -> x.getName().compareTo(y.getName()));
        return r;
    }

    private void evenement(String id, String type) { js("voixEvenement(" + JSONObject.quote(id) + ",'" + type + "')"); }
    private void js(String code) { runOnUiThread(() -> { if (web != null) web.evaluateJavascript(code, null); }); }

    private class Suivi extends UtteranceProgressListener {
        @Override public void onStart(String id) { evenement(id, "start"); }
        @Override public void onDone(String id) { evenement(id, "end"); }
        @Override public void onError(String id) { evenement(id, "error"); }
        @Override public void onStop(String id, boolean interrompu) { }
    }

    private class Pont {
        @JavascriptInterface public void parler(String id, String texte, String voix) { runOnUiThread(() -> dire(id, texte, voix)); }
        @JavascriptInterface public void taire() { runOnUiThread(() -> { attente = null; if (tts != null && pret) tts.stop(); }); }
        @JavascriptInterface public String voix() {
            JSONArray a = new JSONArray();
            if (pret && francais) for (Voice v : voixFrancaises())
                a.put(new JSONArray().put(v.getName()).put(v.getLocale().toLanguageTag()));
            return a.toString();
        }
    }

    /** Retour : jeu, puis menu, puis accueil, puis sortie. */
    @Override public void onBackPressed() {
        if (web == null) { finish(); return; }
        web.evaluateJavascript("(()=>{if(document.getElementById('play').hidden)return 0;document.getElementById('home').click();return 1})()",
            r -> { if (!"1".equals(r)) finish(); });
    }
    @Override protected void onPause() { super.onPause(); attente = null; if (tts != null && pret) tts.stop(); if (web != null) web.onPause(); }
    @Override protected void onResume() { super.onResume(); if (web != null) web.onResume(); }
    @Override protected void onDestroy() {
        if (tts != null) { tts.shutdown(); tts = null; }
        fermerPage();
        super.onDestroy();
    }
    private void fermerPage() {
        if (web == null) return;
        WebView w = web; web = null;
        if (w.getParent() != null) ((ViewGroup) w.getParent()).removeView(w);
        w.destroy();
    }
}
