import SwiftUI
import WebKit
import AVFoundation

/// Jeux de Hibou : affiche le jeu (Web/index.html) et prête la voix française d'Apple au hibou.
@main
struct HibouApp: App {
    var body: some Scene {
        WindowGroup {
            ZStack {
                Color(red: 0.49, green: 0.78, blue: 0.95).ignoresSafeArea()
                GameView()
            }
            .statusBarHidden(true)
        }
    }
}

struct GameView: UIViewRepresentable {
    func makeCoordinator() -> Voice { Voice() }

    func makeUIView(context: Context) -> WKWebView {
        let voice = context.coordinator
        let config = WKWebViewConfiguration()
        config.allowsInlineMediaPlayback = true
        config.mediaTypesRequiringUserActionForPlayback = []

        // La page appelle window.HibouTTS.speak(texte) ; on transmet à la voix d'Apple.
        let shim = """
        window.HibouTTS = {
          speak: function (t) { window.webkit.messageHandlers.tts.postMessage(String(t)); },
          status: function () { return '\(voice.status)'; }
        };
        """
        config.userContentController.addUserScript(
            WKUserScript(source: shim, injectionTime: .atDocumentStart, forMainFrameOnly: true))
        config.userContentController.add(voice, name: "tts")

        let web = WKWebView(frame: .zero, configuration: config)
        web.isOpaque = false
        web.backgroundColor = .clear
        web.scrollView.backgroundColor = .clear
        web.scrollView.bounces = false
        web.scrollView.contentInsetAdjustmentBehavior = .never
        voice.web = web

        if let page = Bundle.module.url(forResource: "index", withExtension: "html", subdirectory: "Web")
            ?? Bundle.main.url(forResource: "index", withExtension: "html", subdirectory: "Web") {
            web.loadFileURL(page, allowingReadAccessTo: page.deletingLastPathComponent())
        }
        return web
    }

    func updateUIView(_ uiView: WKWebView, context: Context) {}
}

final class Voice: NSObject, WKScriptMessageHandler, AVSpeechSynthesizerDelegate {
    weak var web: WKWebView?
    private let synth = AVSpeechSynthesizer()
    private let voice: AVSpeechSynthesisVoice?

    /// "ok" si une voix française est disponible, sinon "nofr".
    var status: String { voice == nil ? "nofr" : "ok" }

    override init() {
        // Meilleure voix française installée (améliorée ou premium si possible).
        let french = AVSpeechSynthesisVoice.speechVoices().filter { $0.language.hasPrefix("fr") }
        func score(_ v: AVSpeechSynthesisVoice) -> Int {
            (v.language == "fr-FR" ? 4 : 0) + v.quality.rawValue
        }
        voice = french.max { score($0) < score($1) } ?? AVSpeechSynthesisVoice(language: "fr-FR")
        super.init()
        synth.delegate = self
        // .playback : Hibou parle même quand le bouton silencieux de l'iPhone est activé.
        try? AVAudioSession.sharedInstance().setCategory(.playback, mode: .spokenAudio, options: [.mixWithOthers])
        try? AVAudioSession.sharedInstance().setActive(true)
    }

    func userContentController(_ controller: WKUserContentController, didReceive message: WKScriptMessage) {
        guard let text = message.body as? String, !text.isEmpty else { return }
        if synth.isSpeaking { synth.stopSpeaking(at: .immediate) }
        let u = AVSpeechUtterance(string: text)
        u.voice = voice
        u.rate = AVSpeechUtteranceDefaultSpeechRate * 0.95
        u.pitchMultiplier = 1.25
        synth.speak(u)
    }

    func speechSynthesizer(_ s: AVSpeechSynthesizer, didStart u: AVSpeechUtterance) { send("start") }
    func speechSynthesizer(_ s: AVSpeechSynthesizer, didFinish u: AVSpeechUtterance) { send("end") }
    func speechSynthesizer(_ s: AVSpeechSynthesizer, didCancel u: AVSpeechUtterance) { send("end") }

    private func send(_ event: String) {
        DispatchQueue.main.async { [weak self] in
            self?.web?.evaluateJavaScript("window.__tts && window.__tts('\(event)')", completionHandler: nil)
        }
    }
}
