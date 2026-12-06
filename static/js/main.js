(() => {
    "use strict";

    const navbar = document.querySelector(".navbar");
    const navLinks = Array.from(document.querySelectorAll('.nav-link[href^="#"]'));
    const sections = navLinks
        .map((link) => document.querySelector(link.getAttribute("href")))
        .filter(Boolean);
    const backToTop = document.getElementById("backToTop");
    const navbarCollapse = document.getElementById("navbarNav");

    /* Navbar con fondo sólido al hacer scroll ----------------------------- */

    const updateNavbar = () => {
        if (navbar) {
            navbar.classList.toggle("is-scrolled", window.scrollY > 20);
        }

        if (backToTop) {
            backToTop.classList.toggle("is-visible", window.scrollY > 600);
        }
    };

    /* Enlace activo según la sección visible ------------------------------ */

    const updateActiveLink = () => {
        if (!sections.length) {
            return;
        }

        const scrollPosition = window.scrollY + 160;
        let currentSection = sections[0];

        sections.forEach((section) => {
            if (section.offsetTop <= scrollPosition) {
                currentSection = section;
            }
        });

        navLinks.forEach((link) => {
            const isActive = link.getAttribute("href") === `#${currentSection.id}`;
            link.classList.toggle("active", isActive);

            if (isActive) {
                link.setAttribute("aria-current", "location");
            } else {
                link.removeAttribute("aria-current");
            }
        });
    };

    let ticking = false;

    const onScroll = () => {
        if (ticking) {
            return;
        }

        ticking = true;
        window.requestAnimationFrame(() => {
            updateNavbar();
            updateActiveLink();
            ticking = false;
        });
    };

    window.addEventListener("scroll", onScroll, { passive: true });
    window.addEventListener("resize", onScroll);
    updateNavbar();
    updateActiveLink();

    /* Cerrar el menú móvil al pulsar un enlace ---------------------------- */

    navLinks.forEach((link) => {
        link.addEventListener("click", () => {
            if (!navbarCollapse || !navbarCollapse.classList.contains("show")) {
                return;
            }

            if (window.bootstrap && window.bootstrap.Collapse) {
                const collapse = window.bootstrap.Collapse.getInstance(navbarCollapse);
                if (collapse) {
                    collapse.hide();
                }
            }
        });
    });

    /* Volver arriba ------------------------------------------------------- */

    if (backToTop) {
        backToTop.addEventListener("click", () => {
            window.scrollTo({ top: 0, behavior: "smooth" });
        });
    }

    /* Animaciones de aparición ------------------------------------------- */

    const revealItems = Array.from(document.querySelectorAll("[data-reveal]"));
    const prefersReducedMotion = window.matchMedia(
        "(prefers-reduced-motion: reduce)"
    ).matches;

    if (!prefersReducedMotion && "IntersectionObserver" in window) {
        document.body.classList.add("reveal-ready");

        const revealObserver = new IntersectionObserver(
            (entries, observer) => {
                entries.forEach((entry) => {
                    if (entry.isIntersecting) {
                        entry.target.classList.add("is-visible");
                        observer.unobserve(entry.target);
                    }
                });
            },
            { threshold: 0.12, rootMargin: "0px 0px -40px 0px" }
        );

        revealItems.forEach((item) => revealObserver.observe(item));
    } else {
        revealItems.forEach((item) => item.classList.add("is-visible"));
    }

    /* Si el formulario vuelve con errores, llevar al usuario a la sección - */

    const contactForm = document.querySelector(".contact-form");
    if (contactForm && contactForm.querySelector(".field-error span")) {
        const contactSection = document.getElementById("contacto");
        if (contactSection) {
            contactSection.scrollIntoView({ behavior: "smooth", block: "start" });
        }
    }
})();
