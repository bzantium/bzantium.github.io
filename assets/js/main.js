(function () {
  "use strict";
  var root = document.documentElement;

  /* ---------- Theme toggle ---------- */
  function currentTheme() {
    var t = root.getAttribute("data-theme");
    if (t) return t;
    return window.matchMedia("(prefers-color-scheme: dark)").matches ? "dark" : "light";
  }
  var themeBtn = document.getElementById("theme-toggle");
  if (themeBtn) {
    themeBtn.addEventListener("click", function () {
      var next = currentTheme() === "dark" ? "light" : "dark";
      root.setAttribute("data-theme", next);
      try { localStorage.setItem("theme", next); } catch (e) {}
      var frame = document.querySelector("iframe.giscus-frame");
      if (frame) frame.contentWindow.postMessage({ giscus: { setConfig: { theme: next } } }, "https://giscus.app");
    });
  }

  /* ---------- Mobile menu ---------- */
  var menuBtn = document.getElementById("menu-toggle");
  var nav = document.getElementById("site-nav");
  if (menuBtn && nav) {
    menuBtn.addEventListener("click", function () {
      var open = nav.classList.toggle("is-open");
      menuBtn.setAttribute("aria-expanded", String(open));
    });
  }

  /* ---------- Toast ---------- */
  var toastEl;
  function toast(msg) {
    if (!toastEl) {
      toastEl = document.createElement("div");
      toastEl.className = "toast";
      toastEl.setAttribute("role", "status");
      document.body.appendChild(toastEl);
    }
    toastEl.textContent = msg;
    toastEl.classList.add("is-visible");
    clearTimeout(toastEl._t);
    toastEl._t = setTimeout(function () { toastEl.classList.remove("is-visible"); }, 1800);
  }
  function copy(text) {
    if (navigator.clipboard && window.isSecureContext) return navigator.clipboard.writeText(text);
    return new Promise(function (resolve, reject) {
      var ta = document.createElement("textarea");
      ta.value = text; ta.style.position = "fixed"; ta.style.opacity = "0";
      document.body.appendChild(ta); ta.select();
      try { document.execCommand("copy") ? resolve() : reject(); } catch (e) { reject(e); }
      document.body.removeChild(ta);
    });
  }

  document.querySelectorAll("[data-copy-link]").forEach(function (btn) {
    btn.addEventListener("click", function () {
      copy(btn.getAttribute("data-copy-link")).then(function () { toast("Link copied"); }, function () { toast("Could not copy the link"); });
    });
  });

  /* ---------- Giscus comments (loaded with the current theme) ---------- */
  var comments = document.getElementById("giscus");
  if (comments) {
    var gs = document.createElement("script");
    gs.src = "https://giscus.app/client.js";
    gs.async = true;
    gs.crossOrigin = "anonymous";
    var attrs = comments.dataset;
    Object.keys(attrs).forEach(function (k) {
      gs.setAttribute("data-" + k.replace(/[A-Z]/g, function (c) { return "-" + c.toLowerCase(); }), attrs[k]);
    });
    gs.setAttribute("data-theme", currentTheme());
    comments.appendChild(gs);
  }

  /* ---------- Email links (address assembled at runtime to deter scrapers) ---------- */
  // A plain click copies the address (mailto: does nothing when no mail app is set up); the link stays a
  // mailto: for modified clicks and the context menu.
  document.querySelectorAll("a[data-mail-user]").forEach(function (a) {
    var addr = a.getAttribute("data-mail-user") + "@" + a.getAttribute("data-mail-domain");
    a.href = "mailto:" + addr;
    a.title = addr;
    a.addEventListener("click", function (e) {
      if (e.metaKey || e.ctrlKey || e.shiftKey || e.altKey || !navigator.clipboard) return;
      e.preventDefault();
      navigator.clipboard.writeText(addr).then(function () {
        a.setAttribute("data-copied", "Copied " + addr);
        clearTimeout(a._t);
        a._t = setTimeout(function () { a.removeAttribute("data-copied"); }, 1800);
      }, function () { window.location.href = a.href; });
    });
  });

  var content = document.getElementById("post-content");

  /* ---------- Code blocks: language label + copy ---------- */
  if (content) {
    // Markdown fences render as div.highlighter-rouge; {% highlight %} renders as figure.highlight.
    var blocks = Array.prototype.filter.call(
      content.querySelectorAll("div.highlighter-rouge, figure.highlight"),
      function (el) { return el.tagName === "DIV" || !el.closest(".highlighter-rouge"); }
    );
    blocks.forEach(function (block) {
      var codeEl = block.querySelector("code[data-lang]");
      var m = block.className.match(/language-(\S+)/);
      var lang = m ? m[1] : (codeEl ? codeEl.getAttribute("data-lang") : "code");
      if (lang === "plaintext") lang = "text";
      var wrap = document.createElement("div");
      wrap.className = "code-block";
      var header = document.createElement("div");
      header.className = "code-header";
      header.innerHTML = '<span>' + lang + '</span><button type="button" class="code-copy" aria-label="Copy code">Copy</button>';
      var inner = block.tagName === "FIGURE" ? block.querySelector("pre") : (block.querySelector(".highlight") || block.firstElementChild);
      if (!inner) return;
      inner.parentNode.insertBefore(wrap, inner);
      wrap.appendChild(header);
      wrap.appendChild(inner);
      var btn = header.querySelector("button");
      btn.addEventListener("click", function () {
        var code = wrap.querySelector("pre code") || wrap.querySelector("pre");
        copy(code.innerText.replace(/\n$/, "")).then(function () {
          btn.textContent = "Copied";
          btn.classList.add("is-copied");
          setTimeout(function () { btn.textContent = "Copy"; btn.classList.remove("is-copied"); }, 1600);
        }, function () { toast("Could not copy the code"); });
      });
    });

    /* ---------- Heading anchors + TOC ---------- */
    var headings = Array.prototype.slice.call(content.querySelectorAll("h2[id], h3[id]"));
    headings.forEach(function (h) {
      var a = document.createElement("a");
      a.className = "anchor";
      a.href = "#" + h.id;
      a.setAttribute("aria-label", "Link to this section");
      a.textContent = "#";
      h.insertBefore(a, h.firstChild);
    });

    var tocEl = document.getElementById("toc");
    if (tocEl && headings.length > 1) {
      var list = document.createElement("ol");
      var currentSub = null;
      var links = [];
      headings.forEach(function (h) {
        var li = document.createElement("li");
        var a = document.createElement("a");
        a.href = "#" + h.id;
        a.textContent = h.textContent.replace(/^#/, "").trim();
        li.appendChild(a);
        links.push(a);
        if (h.tagName === "H2") {
          list.appendChild(li);
          currentSub = document.createElement("ol");
          li.appendChild(currentSub);
        } else {
          (currentSub || list).appendChild(li);
        }
      });
      list.querySelectorAll("ol:empty").forEach(function (o) { o.remove(); });
      tocEl.appendChild(list);

      var setActive = function () {
        var y = window.scrollY + 120;
        var idx = -1;
        for (var i = 0; i < headings.length; i++) {
          if (headings[i].offsetTop <= y) idx = i; else break;
        }
        links.forEach(function (l, i) { l.classList.toggle("is-active", i === idx); });
      };
      window.addEventListener("scroll", setActive, { passive: true });
      setActive();
    } else if (tocEl) {
      var aside = tocEl.closest(".toc");
      if (aside) aside.remove();
    }
  }

  /* ---------- Image zoom (click a post photo to view it full size) ---------- */
  var zoomables = document.querySelectorAll(".prose figure.photo img");
  if (zoomables.length && typeof HTMLDialogElement === "function") {
    var lb = document.createElement("dialog");
    lb.className = "lightbox";
    lb.setAttribute("aria-label", "Enlarged image");
    var lbImg = document.createElement("img");
    lb.appendChild(lbImg);
    document.body.appendChild(lb);
    function cleanup() {
      document.documentElement.classList.remove("has-lightbox");
      lbImg.removeAttribute("src");
      lbImg.alt = "";
    }
    // Clean up directly instead of relying only on the async "close" event.
    lb.addEventListener("click", function () { if (lb.open) lb.close(); cleanup(); });
    lb.addEventListener("cancel", cleanup);   // Esc key
    lb.addEventListener("close", cleanup);
    zoomables.forEach(function (img) {
      img.classList.add("zoomable");
      img.setAttribute("tabindex", "0");
      img.setAttribute("role", "button");
      img.setAttribute("aria-label", img.alt ? "Enlarge image: " + img.alt : "Enlarge image");
      function open() {
        lbImg.src = img.currentSrc || img.src;
        lbImg.alt = img.alt || "Enlarged image";
        document.documentElement.classList.add("has-lightbox");
        lb.showModal();
      }
      img.addEventListener("click", open);
      img.addEventListener("keydown", function (e) {
        if (e.key === "Enter" || e.key === " ") { e.preventDefault(); open(); }
      });
    });
  }

  /* ---------- Scroll: header border, progress, back-to-top ---------- */
  var header = document.getElementById("site-header");
  var progress = document.getElementById("read-progress");
  var toTop = document.getElementById("to-top");
  var ticking = false;
  function onScroll() {
    var y = window.scrollY;
    if (header) header.classList.toggle("is-scrolled", y > 8);
    if (toTop) toTop.classList.toggle("is-visible", y > 600);
    if (progress && content) {
      var start = content.offsetTop;
      var end = start + content.offsetHeight - window.innerHeight;
      var p = Math.min(1, Math.max(0, (y - start + 200) / Math.max(1, end - start + 200)));
      progress.style.transform = "scaleX(" + p + ")";
    }
    ticking = false;
  }
  window.addEventListener("scroll", function () {
    if (!ticking) { window.requestAnimationFrame(onScroll); ticking = true; }
  }, { passive: true });
  onScroll();
  if (toTop) toTop.addEventListener("click", function () { window.scrollTo({ top: 0 }); });
})();

/* Wrap prose tables so they can span the column (display: table) and still scroll sideways on phones. */
(function () {
  var tables = document.querySelectorAll(".prose table");
  for (var i = 0; i < tables.length; i++) {
    var t = tables[i];
    if (t.parentNode.classList && t.parentNode.classList.contains("table-wrap")) continue;
    var w = document.createElement("div");
    w.className = "table-wrap";
    t.parentNode.insertBefore(w, t);
    w.appendChild(t);
  }
})();

/* On phones, show the first two items of each long role in the About timeline, with a button for the rest.
   Extra items get hidden="until-found", so find-in-page still reaches them and opens the list. */
(function () {
  var lists = document.querySelectorAll(".prose .timeline .did");
  if (!lists.length || !window.matchMedia) return;
  var mq = window.matchMedia("screen and (max-width: 720px)");
  var groups = [];
  function sync(g) {
    var collapsed = mq.matches && !g.open;
    for (var j = 0; j < g.extras.length; j++) {
      if (collapsed) g.extras[j].setAttribute("hidden", "until-found");
      else g.extras[j].removeAttribute("hidden");
    }
    g.btn.setAttribute("aria-expanded", g.open ? "true" : "false");
    g.btn.textContent = g.open ? "Show less" : "Show " + g.extras.length + " more";
  }
  function syncAll() { for (var k = 0; k < groups.length; k++) sync(groups[k]); }
  for (var i = 0; i < lists.length; i++) {
    var ul = lists[i];
    var items = Array.prototype.slice.call(ul.children);
    if (items.length - 2 < 2) continue;
    if (!ul.id) ul.id = "did-" + i;
    var btn = document.createElement("button");
    btn.type = "button";
    btn.className = "did-toggle";
    btn.setAttribute("aria-controls", ul.id);
    var g = { ul: ul, btn: btn, extras: items.slice(2), open: false };
    groups.push(g);
    btn.addEventListener("click", (function (g) {
      return function () {
        g.open = !g.open;
        sync(g);
        if (!g.open) g.btn.scrollIntoView({ block: "nearest" });
      };
    })(g));
    for (var j = 0; j < g.extras.length; j++) {
      g.extras[j].addEventListener("beforematch", (function (g) {
        return function () { g.open = true; sync(g); };
      })(g));
    }
    ul.parentNode.insertBefore(btn, ul.nextSibling);
  }
  syncAll();
  if (mq.addEventListener) mq.addEventListener("change", syncAll);
  else if (mq.addListener) mq.addListener(syncAll);
})();

/* ---------- Looping animations (_includes/anim.html) ----------
   Play a video only while it is visible (the other theme's copy is display:none) and on screen;
   pause it otherwise. Readers who ask for reduced motion get the poster and the controls. */
(function () {
  "use strict";
  var videos = document.querySelectorAll("video[data-anim]");
  if (!videos.length) return;
  var reduce = window.matchMedia("(prefers-reduced-motion: reduce)");
  var onScreen = [];

  function sync() {
    Array.prototype.forEach.call(videos, function (v) {
      v.controls = reduce.matches;
      var shown = v.offsetParent !== null;
      if (!reduce.matches && shown && onScreen.indexOf(v) !== -1) {
        if (v.preload === "none") v.preload = "auto";
        var p = v.play();
        if (p && p.catch) p.catch(function () {});
      } else if (!v.paused) {
        v.pause();
      }
    });
  }

  if ("IntersectionObserver" in window) {
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (e) {
        var i = onScreen.indexOf(e.target);
        if (e.isIntersecting && i === -1) onScreen.push(e.target);
        if (!e.isIntersecting && i !== -1) onScreen.splice(i, 1);
      });
      sync();
    }, { threshold: 0.25 });
    Array.prototype.forEach.call(videos, function (v) { io.observe(v); });
  } else {
    onScreen = Array.prototype.slice.call(videos);
    sync();
  }
  // a theme switch swaps which copy is visible
  new MutationObserver(sync).observe(document.documentElement, { attributes: true, attributeFilter: ["data-theme"] });
  // with data-theme unset, the CSS follows the OS scheme, so a switch there swaps the copies too
  [reduce, window.matchMedia("(prefers-color-scheme: dark)")].forEach(function (mq) {
    if (mq.addEventListener) mq.addEventListener("change", sync);
    else if (mq.addListener) mq.addListener(sync);
  });
})();
