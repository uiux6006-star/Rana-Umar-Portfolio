/* ==========================================
        EVENT TRACKING (privacy-friendly, no cookies)
   Counts CV downloads, WhatsApp clicks, live demo clicks and hire clicks.
   Nothing personal is sent: just the event name and the page path.
========================================== */

(function () {

    "use strict";

    const endpoint = "/stats/event/";

    function send(name) {
        const body = JSON.stringify({ name: name, path: location.pathname });
        try {
            if (navigator.sendBeacon) {
                navigator.sendBeacon(endpoint, new Blob([body], { type: "application/json" }));
            } else {
                fetch(endpoint, { method: "POST", body: body, keepalive: true, headers: { "Content-Type": "application/json" } });
            }
        } catch (e) { /* tracking must never break a click */ }
    }

    document.addEventListener("click", (e) => {
        const link = e.target.closest("a[href]");
        if (!link) return;
        const href = link.getAttribute("href") || "";

        if (/\.pdf($|\?)/i.test(href) && /cv/i.test(href)) send("cv_download");
        else if (/wa\.me\//i.test(href)) send("whatsapp_click");
        else if (/\/contact\/?($|[?#])/.test(href) && link.closest(".hero-buttons, .sn-cta, .sf-cta, .hp-why-actions")) send("hire_click");
        else if (link.target === "_blank" && /^https?:\/\//.test(href) && !/github\.com/i.test(href) && link.closest(".pj-icons, .cs-actions, .cs-links, .hp-work-links")) send("live_demo_click");
    }, { capture: true });

})();
