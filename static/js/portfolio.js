/* Bento Portfolio Interactivity: Theme, Nav, Reveal, Modal, Contact, Analytics */
(function () {
  "use strict";

  const root = document.documentElement;
  const themeBtn = document.getElementById("theme-toggle");

  function updateThemeLabel(theme) {
    if (!themeBtn) return;
    themeBtn.textContent = theme === "dark" ? "LIGHT" : "DARK";
    themeBtn.setAttribute("aria-label", theme === "dark" ? "Switch to light theme" : "Switch to dark theme");
  }

  updateThemeLabel(root.getAttribute("data-theme") || "light");

  if (themeBtn) {
    themeBtn.addEventListener("click", function () {
      const current = root.getAttribute("data-theme") === "dark" ? "dark" : "light";
      const next = current === "dark" ? "light" : "dark";
      root.setAttribute("data-theme", next);
      try {
        localStorage.setItem("portfolio-theme", next);
      } catch (_) {}
      updateThemeLabel(next);
    });
  }

  // Mobile drawer toggle
  const menuToggle = document.getElementById("menu-toggle");
  const mobileDrawer = document.getElementById("mobile-drawer");
  if (menuToggle && mobileDrawer) {
    menuToggle.addEventListener("click", function () {
      const open = mobileDrawer.classList.toggle("is-open");
      menuToggle.setAttribute("aria-expanded", String(open));
    });
    mobileDrawer.querySelectorAll("a").forEach(function (link) {
      link.addEventListener("click", function () {
        mobileDrawer.classList.remove("is-open");
        menuToggle.setAttribute("aria-expanded", "false");
      });
    });
  }

  // Scroll reveal via IntersectionObserver
  const prefersReduced = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  const revealEls = document.querySelectorAll(".reveal");
  if (prefersReduced || !("IntersectionObserver" in window)) {
    revealEls.forEach(function (el) {
      el.classList.add("is-visible");
    });
  } else {
    const revealObs = new IntersectionObserver(
      function (entries) {
        entries.forEach(function (entry) {
          if (entry.isIntersecting) {
            entry.target.classList.add("is-visible");
            revealObs.unobserve(entry.target);
          }
        });
      },
      { threshold: 0.1 }
    );
    revealEls.forEach(function (el) {
      revealObs.observe(el);
    });
  }

  // Active section highlight in sticky nav
  const sections = document.querySelectorAll("main section[id]");
  const navLinks = document.querySelectorAll(".nav-link[data-section]");
  if ("IntersectionObserver" in window && sections.length && navLinks.length) {
    const navObs = new IntersectionObserver(
      function (entries) {
        entries.forEach(function (entry) {
          if (entry.isIntersecting) {
            const id = entry.target.getAttribute("id");
            navLinks.forEach(function (link) {
              link.classList.toggle("is-active", link.getAttribute("data-section") === id);
            });
          }
        });
      },
      { rootMargin: "-35% 0px -55% 0px" }
    );
    sections.forEach(function (sec) {
      navObs.observe(sec);
    });
  }

  // CSRF helper
  function getCookie(name) {
    const match = document.cookie.match(new RegExp("(^| )" + name + "=([^;]+)"));
    return match ? decodeURIComponent(match[2]) : "";
  }

  // Track project click
  function trackProjectClick(slug) {
    if (!slug) return;
    const csrf = getCookie("csrftoken") || (document.querySelector('input[name="csrfmiddlewaretoken"]') || {}).value || "";
    fetch("/analytics/track/", {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        "X-CSRFToken": csrf,
      },
      body: JSON.stringify({ event_type: "project_click", project_slug: slug }),
      keepalive: true,
    }).catch(function () {});
  }

  // Project Detail Modal
  const modal = document.getElementById("project-modal");
  const modalTitle = document.getElementById("modal-project-title");
  const modalStatus = document.getElementById("modal-project-status");
  const modalDesc = document.getElementById("modal-project-desc");
  const modalTechs = document.getElementById("modal-project-techs");
  const modalLinks = document.getElementById("modal-project-links");
  const modalClose = document.getElementById("modal-close-btn");

  function closeModal() {
    if (!modal) return;
    modal.classList.remove("is-open");
    modal.setAttribute("aria-hidden", "true");
  }

  function openProjectModal(card) {
    if (!modal || !card) return;
    const slug = card.getAttribute("data-slug") || "";
    const title = card.getAttribute("data-title") || "";
    const status = card.getAttribute("data-status") || "";
    const desc = card.getAttribute("data-description") || "";
    const techs = (card.getAttribute("data-techs") || "").split("|").filter(Boolean);
    const github = card.getAttribute("data-github") || "";
    const live = card.getAttribute("data-live") || "";

    modalTitle.textContent = title;
    modalStatus.textContent = status;
    modalDesc.textContent = desc;

    modalTechs.innerHTML = "";
    techs.forEach(function (t) {
      const span = document.createElement("span");
      span.className = "badge";
      span.textContent = t;
      modalTechs.appendChild(span);
    });

    modalLinks.innerHTML = "";
    if (live) {
      const a = document.createElement("a");
      a.className = "btn btn-accent btn-sm";
      a.href = live;
      a.target = "_blank";
      a.rel = "noopener noreferrer";
      a.textContent = "Live Demo";
      modalLinks.appendChild(a);
    }
    if (github) {
      const a = document.createElement("a");
      a.className = "btn btn-sm";
      a.href = github;
      a.target = "_blank";
      a.rel = "noopener noreferrer";
      a.textContent = "GitHub Repo";
      modalLinks.appendChild(a);
    }

    modal.classList.add("is-open");
    modal.setAttribute("aria-hidden", "false");
    trackProjectClick(slug);
  }

  document.querySelectorAll("[data-open-project]").forEach(function (trigger) {
    trigger.addEventListener("click", function () {
      const card = trigger.closest(".project-card");
      openProjectModal(card);
    });
  });

  document.querySelectorAll("[data-track-project]").forEach(function (link) {
    link.addEventListener("click", function () {
      trackProjectClick(link.getAttribute("data-track-project"));
    });
  });

  if (modalClose) {
    modalClose.addEventListener("click", closeModal);
  }
  if (modal) {
    modal.addEventListener("click", function (e) {
      if (e.target === modal) closeModal();
    });
    document.addEventListener("keydown", function (e) {
      if (e.key === "Escape" && modal.classList.contains("is-open")) {
        closeModal();
      }
    });
  }

  // AJAX Contact Form Submission
  const contactForm = document.getElementById("contact-form");
  const contactStatus = document.getElementById("contact-status");
  if (contactForm && contactStatus) {
    contactForm.addEventListener("submit", function (e) {
      e.preventDefault();
      const submitBtn = contactForm.querySelector('button[type="submit"]');
      if (submitBtn) submitBtn.disabled = true;
      contactStatus.hidden = true;
      contactStatus.className = "form-status";

      fetch(contactForm.action, {
        method: "POST",
        headers: {
          "X-Requested-With": "XMLHttpRequest",
          Accept: "application/json",
        },
        body: new FormData(contactForm),
      })
        .then(function (res) {
          return res.json().then(function (data) {
            return { ok: res.ok, data: data };
          });
        })
        .then(function (result) {
          contactStatus.hidden = false;
          if (result.ok && result.data.ok) {
            contactStatus.classList.add("is-success");
            contactStatus.textContent = result.data.message || "Message sent successfully!";
            contactForm.reset();
          } else {
            contactStatus.classList.add("is-error");
            if (result.data.error) {
              contactStatus.textContent = result.data.error;
            } else if (result.data.errors) {
              const firstKey = Object.keys(result.data.errors)[0];
              contactStatus.textContent = result.data.errors[firstKey][0] || "Please check your inputs.";
            } else {
              contactStatus.textContent = "Unable to send message. Please check your inputs.";
            }
          }
        })
        .catch(function () {
          contactStatus.hidden = false;
          contactStatus.classList.add("is-error");
          contactStatus.textContent = "Network error. Please try again.";
        })
        .finally(function () {
          if (submitBtn) submitBtn.disabled = false;
        });
    });
  }
})();

const localTime = document.querySelector('#local-time');
if (localTime && localTime.closest('.location').textContent.includes('India')) {
  const clock = new Intl.DateTimeFormat('en-GB', {
    timeZone: 'Asia/Kolkata', hour: '2-digit', minute: '2-digit'
  });
  function tick() {
    localTime.textContent = clock.format(new Date()) + ' IST';
  }
  tick();
  setInterval(tick, 10000);
}
