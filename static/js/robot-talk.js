/* ==========================================
        TALKING ROBOT
   - On load: a speech bubble types a welcome, then tips about the site.
   - On click (robot or the speaker button): the robot says it out loud
     with the browser's built-in voice (no files, no services).
   Browsers only allow sound after the visitor clicks, so speaking never
   starts on its own.
========================================== */

(function () {

    "use strict";

    const bubble = document.getElementById("robotSpeech");
    const robot = document.getElementById("robotFigure");
    if (!bubble || !robot) return;

    const textEl = bubble.querySelector(".robot-speech-text");
    const voiceBtn = document.getElementById("robotVoice");
    const reduceMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    const projects = parseInt(bubble.dataset.projects, 10) || 0;
    const canSpeak = "speechSynthesis" in window && "SpeechSynthesisUtterance" in window;

    const lines = [
        "Welcome to RANA UMAR DEVELOPER! 👋",
        `Explore ${projects}+ projects with live demos and case studies.`,
        "Press ` on any page to open my developer terminal.",
        "Need a website? Get a price in the Project Planner.",
        "See my live GitHub activity and TikTok videos below.",
        "Questions? Chat with Rana on WhatsApp anytime.",
    ];

    const speech =
        "Welcome to Rana Umar Developer! I'm the R U D robot. " +
        `Here you can explore ${projects} projects, with live demos and full case studies. ` +
        "Press the back tick key on any page to open the developer terminal. " +
        "Use the Project Planner to see the price of your website in seconds. " +
        "Scroll down for live GitHub activity and TikTok videos. " +
        "And if you have a question, chat with Rana on WhatsApp. Enjoy your visit!";

    /* ---------- Speech bubble ---------- */

    let lineIndex = 0;
    let typeTimer = null;
    let cycleTimer = null;

    function type(text, done) {
        clearTimeout(typeTimer);
        if (reduceMotion) { textEl.textContent = text; done && done(); return; }
        let i = 0;
        textEl.textContent = "";
        (function step() {
            textEl.textContent = text.slice(0, ++i);
            if (i < text.length) typeTimer = setTimeout(step, 28);
            else done && done();
        })();
    }

    function nextLine() {
        type(lines[lineIndex], () => {
            lineIndex = (lineIndex + 1) % lines.length;
            cycleTimer = setTimeout(nextLine, 4200);
        });
    }

    function startBubble() {
        bubble.hidden = false;
        requestAnimationFrame(() => bubble.classList.add("is-on"));
        nextLine();
    }

    // Wait for the intro loader (first visit) before greeting
    const loader = document.getElementById("loader");
    const loaderVisible = () => loader && !document.documentElement.classList.contains("rl-skip") && getComputedStyle(loader).display !== "none" && !loader.classList.contains("is-done") && !loader.classList.contains("is-hidden");
    let waited = 0;
    (function waitForLoader() {
        if (loaderVisible() && waited < 6000) { waited += 250; setTimeout(waitForLoader, 250); return; }
        setTimeout(startBubble, 600);
    })();

    /* ---------- Voice ---------- */

    if (!canSpeak && voiceBtn) voiceBtn.hidden = true;

    function pickVoice() {
        const voices = window.speechSynthesis.getVoices();
        return voices.find((v) => /en[-_](US|GB|IN)/i.test(v.lang) && /google|natural|online|microsoft/i.test(v.name))
            || voices.find((v) => /^en/i.test(v.lang))
            || null;
    }

    function stopTalking() {
        window.speechSynthesis.cancel();
        robot.classList.remove("is-talking");
        voiceBtn && voiceBtn.classList.remove("is-on");
    }

    function talk() {
        if (!canSpeak) return;
        if (window.speechSynthesis.speaking) { stopTalking(); return; }

        const u = new SpeechSynthesisUtterance(speech);
        const voice = pickVoice();
        if (voice) u.voice = voice;
        u.lang = (voice && voice.lang) || "en-US";
        u.rate = 1;
        u.pitch = 1.1;
        u.onstart = () => {
            robot.classList.add("is-talking");
            voiceBtn && voiceBtn.classList.add("is-on");
        };
        u.onend = u.onerror = () => {
            robot.classList.remove("is-talking");
            voiceBtn && voiceBtn.classList.remove("is-on");
        };

        // Show the welcome in the bubble while speaking
        clearTimeout(cycleTimer);
        lineIndex = 0;
        if (bubble.hidden) startBubble(); else nextLine();

        window.speechSynthesis.cancel();
        window.speechSynthesis.speak(u);
    }

    // Some browsers load voices a moment later
    if (canSpeak) window.speechSynthesis.onvoiceschanged = () => {};

    voiceBtn && voiceBtn.addEventListener("click", (e) => { e.stopPropagation(); talk(); });
    robot.addEventListener("click", talk);
    robot.addEventListener("keydown", (e) => { if (e.key === "Enter" || e.key === " ") talk(); });

    // Stop talking when the visitor leaves the page
    window.addEventListener("pagehide", () => canSpeak && stopTalking());

})();
