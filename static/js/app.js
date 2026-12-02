// Custom site JavaScript. Loaded with `defer` from templates/base.html.
document.addEventListener("DOMContentLoaded", () => {
  document.documentElement.dataset.js = "ready";

  // Mobile menu toggle.
  const toggle = document.getElementById("menu-toggle");
  const menu = document.getElementById("mobile-menu");
  if (toggle && menu) {
    toggle.addEventListener("click", () => {
      const open = menu.classList.toggle("hidden") === false;
      toggle.setAttribute("aria-expanded", String(open));
      toggle.setAttribute("aria-label", open ? "Close menu" : "Open menu");
    });

    // Close after following a link so the next page starts on top.
    menu.addEventListener("click", (event) => {
      if (event.target.closest("a")) {
        menu.classList.add("hidden");
        toggle.setAttribute("aria-expanded", "false");
        toggle.setAttribute("aria-label", "Open menu");
      }
    });
  }

  // User-spotlight tabs: one visible panel at a time.
  const spotTabs = document.querySelectorAll(".spot-tab");
  const spotPanels = document.querySelectorAll("[data-spot-panel]");
  if (spotTabs.length && spotPanels.length) {
    spotTabs.forEach((tab) => {
      tab.addEventListener("click", () => {
        const target = tab.dataset.spot;
        spotTabs.forEach((t) => {
          const active = t === tab;
          t.classList.toggle("is-active", active);
          t.setAttribute("aria-selected", String(active));
        });
        spotPanels.forEach((panel) => {
          panel.classList.toggle("hidden", panel.dataset.spotPanel !== target);
        });
      });
    });
  }

  // Featured News: two manual slides with progress-tab controls.
  const news = document.querySelector("[data-news-carousel]");
  if (news) {
    const slides = Array.from(news.querySelectorAll("[data-news-slide]"));
    const dots = Array.from(news.querySelectorAll("[data-news-dot]"));
    const controls = news.querySelector('[aria-label="Featured news slides"]');
    let current = 0;

    const show = (index) => {
      current = (index + slides.length) % slides.length;
      slides.forEach((slide, i) => {
        slide.classList.toggle("is-active", i === current);
        slide.setAttribute("aria-hidden", String(i !== current));
      });
      dots.forEach((dot, i) => dot.setAttribute("aria-pressed", String(i === current)));
    };

    dots.forEach((dot, i) => dot.addEventListener("click", () => show(i)));
    if (controls) {
      controls.addEventListener("keydown", (event) => {
        if (event.key !== "ArrowLeft" && event.key !== "ArrowRight") return;
        event.preventDefault();
        show(current + (event.key === "ArrowRight" ? 1 : -1));
        dots[current].focus();
      });
    }
    show(0);
  }

  // Newsletter pop-up: opened from the footer sign-up button.
  const newsletter = document.getElementById("newsletter-popup");
  if (newsletter) {
    const openers = document.querySelectorAll("[data-newsletter-open]");
    const closers = newsletter.querySelectorAll("[data-newsletter-close]");
    let lastFocused = null;

    const open = () => {
      lastFocused = document.activeElement;
      newsletter.classList.remove("hidden");
      document.body.style.overflow = "hidden";
      const first = newsletter.querySelector("input");
      if (first) first.focus();
    };

    const close = () => {
      newsletter.classList.add("hidden");
      document.body.style.overflow = "";
      if (lastFocused && lastFocused.focus) lastFocused.focus();
    };

    openers.forEach((button) => button.addEventListener("click", open));
    closers.forEach((element) => element.addEventListener("click", close));

    document.addEventListener("keydown", (event) => {
      if (event.key === "Escape" && !newsletter.classList.contains("hidden")) close();
    });
  }

  // YouTube cards: the privacy-enhanced player loads only after a click, so the
  // home page stays light and YouTube sets nothing until someone presses play.
  document.querySelectorAll("[data-youtube-id]").forEach((button) => {
    button.addEventListener("click", () => {
      if (button.querySelector("iframe")) return;
      const frame = document.createElement("iframe");
      frame.src = `https://www.youtube-nocookie.com/embed/${encodeURIComponent(
        button.dataset.youtubeId
      )}?autoplay=1&rel=0`;
      frame.title = button.getAttribute("aria-label") || "YouTube video";
      frame.className = "absolute inset-0 h-full w-full";
      frame.allow =
        "accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share";
      frame.allowFullscreen = true;
      frame.setAttribute("referrerpolicy", "strict-origin-when-cross-origin");
      frame.loading = "lazy";
      button.replaceChildren(frame);
      button.classList.remove("cursor-pointer");
      button.removeAttribute("aria-label");
    });
  });

  // Sections rise in once, when they first reach the viewport. Cards already
  // on screen at load are marked immediately so nothing flashes, and reduced
  // motion skips the effect entirely.
  const reduceMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  const sections = document.querySelectorAll("#site-main > section");
  if (sections.length && !reduceMotion && "IntersectionObserver" in window) {
    const observer = new IntersectionObserver(
      (entries) => {
        entries.forEach((entry) => {
          if (!entry.isIntersecting) return;
          entry.target.classList.add("is-in");
          observer.unobserve(entry.target);
        });
      },
      { rootMargin: "0px 0px -8% 0px", threshold: 0.12 }
    );

    sections.forEach((section) => {
      if (section.classList.contains("hero-home")) return;
      if (section.getBoundingClientRect().top < window.innerHeight * 0.85) return;
      section.classList.add("reveal");
      observer.observe(section);
    });
  }

  // Virtual tour: the self-hosted video opens in a dialog from the section image.
  const tourModal = document.querySelector("[data-tour-modal]");
  const tourPlayer = document.querySelector("[data-tour-player]");
  const tourOpeners = document.querySelectorAll("[data-tour-open]");
  if (tourModal && tourPlayer && tourOpeners.length) {
    let lastFocus = null;

    const closeTour = () => {
      tourModal.classList.add("hidden");
      document.documentElement.classList.remove("overflow-hidden");
      tourPlayer.pause();
      if (lastFocus && lastFocus.focus) lastFocus.focus();
    };

    tourOpeners.forEach((opener) => {
      opener.addEventListener("click", () => {
        lastFocus = opener;
        tourModal.classList.remove("hidden");
        document.documentElement.classList.add("overflow-hidden");
        tourModal.querySelector("[data-tour-close]").focus();
        tourPlayer.play().catch(() => {});
      });
    });

    tourModal.querySelectorAll("[data-tour-close]").forEach((closer) => {
      closer.addEventListener("click", closeTour);
    });

    document.addEventListener("keydown", (event) => {
      if (event.key === "Escape" && !tourModal.classList.contains("hidden")) closeTour();
    });
  }

  // Back-to-top button: shown once the page has scrolled a screenful.
  const toTop = document.getElementById("back-to-top");
  if (toTop) {
    const sync = () => {
      toTop.classList.toggle("hidden", window.scrollY < 400);
    };
    sync();
    window.addEventListener("scroll", sync, { passive: true });
    toTop.addEventListener("click", (event) => {
      event.preventDefault();
      window.scrollTo({ top: 0, behavior: "smooth" });
    });
  }
});
