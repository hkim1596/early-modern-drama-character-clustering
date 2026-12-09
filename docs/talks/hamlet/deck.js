(() => {
  "use strict";

  function initialize() {
    const byId = id => document.getElementById(id);
    const stage = byId("stage");
    const slides = Array.from(stage?.querySelectorAll("article.slide") || []);
    if (!slides.length || stage.dataset.navigationReady) return;
    stage.dataset.navigationReady = "true";

    const root = document.documentElement;
    const drawer = byId("drawer");
    const drawerTitle = byId("drawer-title");
    const drawerBody = byId("drawer-body");
    const jump = byId("jump");
    const currentIndexFor = new Map(slides.map((slide, index) => [slide.dataset.key, index]));
    const languagePreferenceKey = "frontiers-dramatic-voices.language";
    const words = {
      en: { contents: "Contents", notes: "Speaker notes", sources: "Sources", slide: "Slide",
        previous: "Previous slide", next: "Next slide", skip: "Skip to the current slide",
        presentation: "Start presentation mode", exit: "Exit presentation mode", close: "Close" },
      ko: { contents: "목차", notes: "발표자 노트", sources: "출처", slide: "슬라이드",
        previous: "이전 슬라이드", next: "다음 슬라이드", skip: "현재 슬라이드로 건너뛰기",
        presentation: "발표 모드 시작", exit: "발표 모드 종료", close: "닫기" }
    };
    let language = root.lang === "ko" ? "ko" : "en";
    try {
      const preference = localStorage.getItem(languagePreferenceKey);
      if (words[preference]) language = preference;
    } catch { /* The deck also runs from local files with storage disabled. */ }
    const reading = new URLSearchParams(location.search).get("view") === "text";
    let index = -1;
    let drawerKind = "";
    let presenting = false;
    let requestingFullscreen = false;

    function indexFromHash() {
      let key;
      try { key = decodeURIComponent(location.hash.slice(1)); } catch { return undefined; }
      return currentIndexFor.get(key);
    }

    function titleOf(slide) {
      return slide.getAttribute("data-title-" + language) || slide.dataset.titleEn || slide.dataset.key;
    }

    function groupOf(slide) {
      return (language === "ko" && slide.dataset.groupKo) || slide.dataset.group || "";
    }

    function setLabel(element, value) {
      if (element) element.setAttribute("aria-label", value);
    }

    function syncPresentationControls() {
      root.classList.toggle("presenting", presenting);
      document.body.classList.toggle("presenting", presenting);
      const control = byId("present");
      if (control) {
        control.setAttribute("aria-pressed", String(presenting));
        control.title = presenting ? words[language].exit : words[language].presentation;
        setLabel(control, control.title);
      }
    }

    function setProgress() {
      const current = index + 1;
      const meter = byId("meter");
      const count = byId("count");
      if (count) {
        count.textContent = String(current).padStart(2, "0") + " / " + String(slides.length).padStart(2, "0");
        setLabel(count, words[language].slide + " " + current + " / " + slides.length);
      }
      const percent = (current / slides.length) * 100 + "%";
      root.style.setProperty("--progress", percent);
      if (!meter) return;
      if (meter.tagName === "PROGRESS" || meter.tagName === "METER") {
        meter.max = slides.length;
        meter.value = current;
      } else {
        meter.style.width = percent;
        meter.setAttribute("role", "progressbar");
        meter.setAttribute("aria-valuemin", "0");
        meter.setAttribute("aria-valuemax", String(slides.length));
        meter.setAttribute("aria-valuenow", String(current));
      }
      setLabel(meter, words[language].slide + " " + current + " / " + slides.length);
    }

    function focusSlide() {
      const article = slides[index];
      article.setAttribute("tabindex", "-1");
      article.focus({ preventScroll: true });
    }

    function selectSlide(nextIndex, changeHistory = false, focus = false) {
      if (!Number.isInteger(nextIndex) || nextIndex < 0 || nextIndex >= slides.length) return;
      const previous = index;
      index = nextIndex;
      slides.forEach((slide, position) => {
        const active = position === index;
        slide.hidden = !active;
        slide.classList.toggle("active", active);
        slide.classList.toggle("is-active", active);
        slide.setAttribute("aria-hidden", String(!active));
      });
      if (changeHistory && indexFromHash() !== index) {
        const hash = "#" + encodeURIComponent(slides[index].dataset.key);
        try { history.pushState(null, "", hash); } catch { location.hash = hash; }
      }
      if (jump) jump.value = slides[index].dataset.key;
      if (byId("prev")) byId("prev").disabled = index === 0;
      if (byId("next")) byId("next").disabled = index === slides.length - 1;
      setProgress();
      if (previous !== index) {
        stage.scrollTop = 0;
        document.scrollingElement?.scrollTo(0, 0);
        slides[index].scrollTop = 0;
      }
      const readLink = byId("read-talk");
      if (readLink) readLink.href = "?view=text#reading-" + slides[index].dataset.key;
      if (drawer.open) fillDrawer();
      if (focus) focusSlide();
    }

    function fillJump() {
      if (!jump) return;
      const fragment = document.createDocumentFragment();
      let last = null, group = null;
      slides.forEach((slide, i) => {
        const label = groupOf(slide);
        if (last !== label) {
          group = label ? document.createElement("optgroup") : fragment;
          if (label) { group.label = label; fragment.append(group); }
          last = label;
        }
        const opt = document.createElement("option");
        opt.value = slide.dataset.key;
        opt.textContent = String(i + 1).padStart(2, "0") + " · " + titleOf(slide);
        group.append(opt);
      });
      jump.replaceChildren(fragment);
      if (index >= 0) jump.value = slides[index].dataset.key;
    }

    function fillContents() {
      let last = null, list = null;
      slides.forEach((slide, i) => {
        const label = groupOf(slide);
        if (label !== last) {
          const section = document.createElement("section");
          section.className = "toc-group";
          if (label) {
            const heading = document.createElement("h3");
            heading.textContent = label;
            section.append(heading);
          }
          list = document.createElement("ol");
          list.start = i + 1;
          section.append(list);
          drawerBody.append(section);
          last = label;
        }
        const item = document.createElement("li");
        const button = document.createElement("button");
        button.type = "button";
        button.className = "toc-item" + (i === index ? " active" : "");
        button.textContent = titleOf(slide);
        if (i === index) button.setAttribute("aria-current", "step");
        button.addEventListener("click", () => {
          drawer.close();
          selectSlide(i, true, true);
        });
        item.append(button);
        list.append(item);
      });
    }

    function fillNotes() {
      const slide = slides[index];
      const heading = document.createElement("h3");
      heading.className = "notes-heading";
      heading.textContent = titleOf(slide);
      drawerBody.append(heading);
      const when = slide.dataset.time;
      let time = byId("notes-time");
      if (when && !time) {
        time = document.createElement("p");
        time.id = "notes-time";
        time.className = "notes-time";
        drawerBody.append(time);
      }
      if (time) { time.hidden = !when; time.textContent = language === "ko" ? (when || "").replace(/\s*min$/, "분") : when || ""; }
      const note = slide.querySelector("template.note");
      if (note) {
        const block = document.createElement("div");
        block.className = "notes-content";
        block.append(note.content.cloneNode(true));
        drawerBody.append(block);
      }
      const sources = slide.querySelector("template.sources");
      if (sources && sources.content.textContent.trim()) {
        const section = document.createElement("section");
        section.className = "notes-sources";
        const heading = document.createElement("h3");
        heading.textContent = words[language].sources;
        section.append(heading, sources.content.cloneNode(true));
        drawerBody.append(section);
      }
    }

    function fillDrawer() {
      if (!drawerBody || !drawerTitle || !drawerKind) return;
      drawerTitle.textContent = words[language][drawerKind];
      drawerBody.replaceChildren();
      if (drawerKind === "contents") {
        if (byId("notes-time")) byId("notes-time").hidden = true;
        fillContents();
      } else {
        fillNotes();
      }
    }

    function openDrawer(kind) {
      drawerKind = kind;
      fillDrawer();
      if (!drawer.open) drawer.showModal();
      drawer.scrollTop = 0;
      drawerBody.scrollTop = 0;
    }

    function setLanguage(nextLanguage, remember = false) {
      language = nextLanguage;
      root.lang = language;
      if (remember) {
        try { localStorage.setItem(languagePreferenceKey, language); } catch { /* optional */ }
      }
      for (const code of ["en", "ko"]) {
        const b = byId("lang-" + code);
        if (b) {
          b.setAttribute("aria-pressed", String(code === language));
          b.classList.toggle("active", code === language);
        }
      }
      const w = words[language];
      setLabel(jump, w.slide);
      setLabel(byId("prev"), w.previous);
      setLabel(byId("next"), w.next);
      setLabel(byId("drawer-close"), w.close);
      setLabel(byId("contents"), w.contents);
      setLabel(byId("notes"), w.notes);
      const skip = document.querySelector(".skip");
      if (skip) setLabel(skip, reading ? (language === "ko" ? "발표 원고로 건너뛰기" : "Skip to manuscript") : w.skip);
      syncPresentationControls();
      fillJump();
      if (index >= 0) setProgress();
      if (drawer.open) fillDrawer();
    }

    async function togglePresentation() {
      if (requestingFullscreen) return;
      if (presenting) {
        presenting = false;
        syncPresentationControls();
        if (document.fullscreenElement && document.exitFullscreen) {
          try { await document.exitFullscreen(); } catch { /* CSS mode already restored. */ }
        }
      } else {
        presenting = true;
        syncPresentationControls();
        if (root.requestFullscreen && !document.fullscreenElement) {
          requestingFullscreen = true;
          try { await root.requestFullscreen(); } catch { /* CSS presentation mode remains active. */ }
          finally { requestingFullscreen = false; }
        }
      }
    }

    byId("prev")?.addEventListener("click", () => selectSlide(index - 1, true));
    byId("next")?.addEventListener("click", () => selectSlide(index + 1, true));
    jump?.addEventListener("change", () => selectSlide(currentIndexFor.get(jump.value), true));
    byId("lang-en")?.addEventListener("click", () => setLanguage("en", true));
    byId("lang-ko")?.addEventListener("click", () => setLanguage("ko", true));
    byId("contents")?.addEventListener("click", () => openDrawer("contents"));
    byId("notes")?.addEventListener("click", () => openDrawer("notes"));
    byId("present")?.addEventListener("click", togglePresentation);
    byId("drawer-close")?.addEventListener("click", () => drawer.close());
    drawer.addEventListener("close", () => { drawerKind = ""; });
    drawer.addEventListener("click", e => {
      if (e.target !== drawer) return;
      const b = drawer.getBoundingClientRect();
      if (e.clientX < b.left || e.clientX > b.right || e.clientY < b.top || e.clientY > b.bottom) drawer.close();
    });

    document.addEventListener("fullscreenchange", () => {
      presenting = !!document.fullscreenElement;
      syncPresentationControls();
    });

    for (const skip of document.querySelectorAll('a[href="#stage"]')) {
      skip.addEventListener("click", e => { if (!reading) { e.preventDefault(); focusSlide(); } });
    }

    function fromHistory() {
      if (reading) return;
      const target = indexFromHash();
      if (target !== undefined) selectSlide(target);
      else if (!location.hash) selectSlide(0);
    }
    window.addEventListener("popstate", fromHistory);
    window.addEventListener("hashchange", fromHistory);

    document.addEventListener("keydown", e => {
      if (reading || e.defaultPrevented || e.isComposing || e.altKey || e.ctrlKey || e.metaKey) return;
      if (drawer.open) return;
      if (e.key === "Escape" && presenting) {
        e.preventDefault();
        togglePresentation();
        return;
      }
      const target = e.target instanceof Element ? e.target : null;
      if (target?.closest('textarea,input,select,[contenteditable="true"]')) return;
      if ((e.key === " " || e.key === "Spacebar") && target?.closest("a,button,summary")) return;
      let nextIndex;
      if (["ArrowRight", "PageDown"].includes(e.key) || (e.key === " " && !e.shiftKey)) nextIndex = index + 1;
      if (["ArrowLeft", "PageUp"].includes(e.key) || (e.key === " " && e.shiftKey)) nextIndex = index - 1;
      if (e.key === "Home") nextIndex = 0;
      if (e.key === "End") nextIndex = slides.length - 1;
      if (nextIndex !== undefined) { e.preventDefault(); selectSlide(nextIndex, true, true); }
    });

    function showReadingView() {
      const reader = byId("manuscript");
      reader.hidden = false;
      document.body.classList.add("reading");
      stage.hidden = true;
      const body = byId("reading-sections"), list = byId("reading-outline");
      function bilingual(english, korean) {
        const fragment = document.createDocumentFragment();
        for (const [lang, text] of [["en", english], ["ko", korean]]) {
          const span = document.createElement("span");
          span.lang = lang; span.dataset.lang = lang; span.textContent = text;
          fragment.append(span);
        }
        return fragment;
      }
      for (const [i, slide] of slides.entries()) {
        const part = document.createElement("section");
        part.id = "reading-" + slide.dataset.key;
        part.className = "reading-part";
        const item = document.createElement("li"), anchor = document.createElement("a");
        anchor.href = "#" + part.id;
        anchor.append(bilingual(slide.dataset.titleEn, slide.dataset.titleKo));
        item.append(anchor); list.append(item);
        const chapter = document.createElement("div");
        chapter.className = "reading-meta";
        const time = slide.dataset.time;
        chapter.append(bilingual(slide.dataset.group + "  /  " + time,
                                  slide.dataset.groupKo + "  /  " + time.replace(/\s*min$/, "분")));
        const heading = document.createElement("h2");
        heading.append(bilingual(slide.dataset.titleEn, slide.dataset.titleKo));
        part.append(chapter, heading);
        for (const quotation of slide.querySelectorAll("figure.quotation")) {
          part.append(quotation.cloneNode(true));
        }
        part.append(slide.querySelector("template.note").content.cloneNode(true));
        const show = document.createElement("a");
        show.className = "back-slide";
        show.href = "?view=slides#" + slide.dataset.key;
        show.append(bilingual("Open slide " + (i+1), (i+1) + "번 슬라이드 열기"));
        const source = document.createElement("details"), summary = document.createElement("summary");
        summary.append(bilingual("Sources", "출처"));
        source.append(summary, slide.querySelector("template.sources").content.cloneNode(true));
        part.append(show, source); body.append(part);
      }
      const skip = document.querySelector(".skip");
      if (skip) {
        skip.href = "#manuscript";
        skip.addEventListener("click", e => { e.preventDefault(); reader.focus(); });
      }
      byId("print-talk").addEventListener("click", () => window.print());
      if (location.hash.startsWith("#reading-")) {
        requestAnimationFrame(() => document.getElementById(location.hash.slice(1))?.scrollIntoView());
      }
    }
    setLanguage(language);
    if (reading) showReadingView();
    else selectSlide(indexFromHash() ?? 0);
  }

  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", initialize, { once: true });
  else initialize();
})();
