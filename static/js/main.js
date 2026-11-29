/**
 * KonsulIn — Skrip Interaktivitas & Animasi Beranda
 * Efek Scroll Reveal, Smooth Scrolling, & Micro-interactions
 */

document.addEventListener("DOMContentLoaded", () => {
  // 1. Inisialisasi Scroll Reveal dengan IntersectionObserver
  const revealElements = document.querySelectorAll(
    ".section-head, .feature-card, .role-card, .step-card, .cta-box"
  );

  if ("IntersectionObserver" in window) {
    const observerOptions = {
      root: null,
      rootMargin: "0px 0px -60px 0px",
      threshold: 0.15,
    };

    const revealObserver = new IntersectionObserver((entries, observer) => {
      entries.forEach((entry) => {
        if (entry.isIntersecting) {
          entry.target.classList.add("revealed");
          observer.unobserve(entry.target);
        }
      });
    }, observerOptions);

    revealElements.forEach((el, index) => {
      el.classList.add("reveal-init");
      revealObserver.observe(el);
    });
  } else {
    // Fallback jika browser tidak mendukung observer
    revealElements.forEach((el) => el.classList.add("revealed"));
  }

  // 2. Smooth Scrolling untuk link anchor navbar
  const anchorLinks = document.querySelectorAll('a[href^="#"], a[href*="#"]');
  anchorLinks.forEach((link) => {
    link.addEventListener("click", function (e) {
      const href = this.getAttribute("href");
      const hashIndex = href.indexOf("#");

      if (hashIndex !== -1) {
        const hash = href.substring(hashIndex);
        const targetElement = document.querySelector(hash);

        // Jika link mengarah ke id di halaman yang sama
        if (targetElement && (href.startsWith("#") || window.location.pathname === "/")) {
          e.preventDefault();
          targetElement.scrollIntoView({
            behavior: "smooth",
            block: "start",
          });

          // Update hash di URL tanpa lompat
          history.pushState(null, null, hash);
        }
      }
    });
  });

  // 3. Efek Hover Tilt halus untuk kartu pratinjau hero
  const mockupCard = document.querySelector(".mockup-card");
  if (mockupCard && window.matchMedia("(hover: hover)").matches) {
    mockupCard.addEventListener("mousemove", (e) => {
      const rect = mockupCard.getBoundingClientRect();
      const x = e.clientX - rect.left - rect.width / 2;
      const y = e.clientY - rect.top - rect.height / 2;
      const rotateX = -(y / rect.height) * 8;
      const rotateY = (x / rect.width) * 8;

      mockupCard.style.transform = `perspective(1000px) rotateX(${rotateX.toFixed(
        2
      )}deg) rotateY(${rotateY.toFixed(2)}deg) translateY(-4px)`;
    });

    mockupCard.addEventListener("mouseleave", () => {
      mockupCard.style.transform = "";
    });
  }
});