(() => {
    "use strict";

    const navbar = document.querySelector(".navbar");
    const navLinks = Array.from(document.querySelectorAll('.nav-link[href^="#"]'));
    const sections = navLinks
        .map((link) => document.querySelector(link.getAttribute("href")))
        .filter(Boolean);
    const backToTop = document.getElementById("backToTop");
    const navbarCollapse = document.getElementById("navbarNav");
    const heroSection = document.getElementById("inicio");
    const heroTerminal = document.querySelector(".hero-terminal");
    const progressBar = document.querySelector(".scroll-progress span");
    const contactForm = document.querySelector(".contact-form");

    const prefersReducedMotion = window.matchMedia(
        "(prefers-reduced-motion: reduce)"
    ).matches;
    const hasFinePointer = window.matchMedia(
        "(hover: hover) and (pointer: fine)"
    ).matches;

    /* Barra de progreso de lectura --------------------------------------- */

    const updateScrollProgress = () => {
        if (!progressBar) {
            return;
        }

        const scrollable =
            document.documentElement.scrollHeight - window.innerHeight;
        const progress = scrollable > 0 ? window.scrollY / scrollable : 0;
        const clamped = Math.min(Math.max(progress, 0), 1);

        progressBar.style.transform = `scaleX(${clamped})`;
    };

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
            updateScrollProgress();
            ticking = false;
        });
    };

    window.addEventListener("scroll", onScroll, { passive: true });
    window.addEventListener("resize", onScroll);
    updateNavbar();
    updateActiveLink();
    updateScrollProgress();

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
            window.scrollTo({
                top: 0,
                behavior: prefersReducedMotion ? "auto" : "smooth",
            });
        });
    }

    /* Terminal del hero: líneas que aparecen y cursor parpadeante ---------- */

    const prepareTerminalLines = () => {
        if (!heroTerminal || prefersReducedMotion) {
            return;
        }

        const code = heroTerminal.querySelector("code");
        if (!code || code.dataset.animated === "true") {
            return;
        }

        const lines = code.innerHTML.split("\n");
        code.innerHTML = lines
            .map((line) => {
                const content = line || "&nbsp;";
                return `<span class="terminal-line">${content}</span>`;
            })
            .join("");

        code.querySelectorAll(".terminal-line").forEach((line, index) => {
            line.style.setProperty("--line-index", index);
        });

        const lastLine = code.querySelector(".terminal-line:last-child");
        if (lastLine) {
            lastLine.insertAdjacentHTML(
                "beforeend",
                ' <span class="terminal-cursor" aria-hidden="true">▋</span>'
            );
        }

        code.dataset.animated = "true";
    };

    prepareTerminalLines();

    /* Parallax suave del terminal con el puntero --------------------------- */

    const setupHeroParallax = () => {
        if (
            !heroSection ||
            !heroTerminal ||
            prefersReducedMotion ||
            !hasFinePointer
        ) {
            return;
        }

        const resetParallax = () => {
            [
                "--parallax-x",
                "--parallax-y",
                "--parallax-rot-x",
                "--parallax-rot-y",
            ].forEach((property) => {
                heroTerminal.style.removeProperty(property);
            });
        };

        heroSection.addEventListener("pointermove", (event) => {
            const rect = heroSection.getBoundingClientRect();
            const x = (event.clientX - rect.left) / rect.width - 0.5;
            const y = (event.clientY - rect.top) / rect.height - 0.5;

            heroTerminal.style.setProperty(
                "--parallax-x",
                `${(-x * 14).toFixed(2)}px`
            );
            heroTerminal.style.setProperty(
                "--parallax-y",
                `${(-y * 10).toFixed(2)}px`
            );
            heroTerminal.style.setProperty(
                "--parallax-rot-x",
                `${(y * 4).toFixed(2)}deg`
            );
            heroTerminal.style.setProperty(
                "--parallax-rot-y",
                `${(-x * 5).toFixed(2)}deg`
            );
        });

        heroSection.addEventListener("pointerleave", resetParallax);
        heroSection.addEventListener("pointercancel", resetParallax);
    };

    setupHeroParallax();

    /* Inclinación 3D y brillo que sigue al cursor en las tarjetas ---------- */

    const setupCardInteractions = () => {
        const cards = Array.from(
            document.querySelectorAll(
                ".project-card, .tech-category, .about-panel, .contact-form-card"
            )
        );

        if (!cards.length || !hasFinePointer || prefersReducedMotion) {
            return;
        }

        const tiltCards = new Set(
            Array.from(
                document.querySelectorAll(
                    ".project-card, .tech-category, .about-panel"
                )
            )
        );

        cards.forEach((card) => {
            card.classList.add("spotlight");

            const canTilt = tiltCards.has(card);
            if (canTilt) {
                card.classList.add("tilt");
            }

            const resetCard = () => {
                card.classList.remove("is-pointer-active");

                if (canTilt) {
                    card.style.setProperty("--tilt-x", "0deg");
                    card.style.setProperty("--tilt-y", "0deg");
                }
            };

            card.addEventListener("pointermove", (event) => {
                const rect = card.getBoundingClientRect();
                const x = (event.clientX - rect.left) / rect.width;
                const y = (event.clientY - rect.top) / rect.height;

                card.style.setProperty("--spot-x", `${(x * 100).toFixed(1)}%`);
                card.style.setProperty("--spot-y", `${(y * 100).toFixed(1)}%`);
                card.classList.add("is-pointer-active");

                if (canTilt) {
                    card.style.setProperty(
                        "--tilt-x",
                        `${((0.5 - y) * 4).toFixed(2)}deg`
                    );
                    card.style.setProperty(
                        "--tilt-y",
                        `${((x - 0.5) * 4).toFixed(2)}deg`
                    );
                }
            });

            card.addEventListener("pointerleave", resetCard);
            card.addEventListener("pointercancel", resetCard);
        });
    };

    setupCardInteractions();

    /* Animaciones de aparición ------------------------------------------- */

    const revealItems = Array.from(document.querySelectorAll("[data-reveal]"));

    if (!prefersReducedMotion && "IntersectionObserver" in window) {
        document.body.classList.add("reveal-ready");

        const revealGroups = new Map();
        revealItems.forEach((item) => {
            const group = revealGroups.get(item.parentElement) || [];
            group.push(item);
            revealGroups.set(item.parentElement, group);
        });

        revealGroups.forEach((group) => {
            group.forEach((item, index) => {
                item.style.transitionDelay = `${Math.min(index, 5) * 80}ms`;
            });
        });

        const revealObserver = new IntersectionObserver(
            (entries, observer) => {
                entries.forEach((entry) => {
                    if (entry.isIntersecting) {
                        entry.target.classList.add("is-visible");
                        observer.unobserve(entry.target);

                        window.setTimeout(() => {
                            entry.target.style.transitionDelay = "";
                        }, 900 + (parseFloat(entry.target.style.transitionDelay) || 0));
                    }
                });
            },
            { threshold: 0.12, rootMargin: "0px 0px -40px 0px" }
        );

        revealItems.forEach((item) => revealObserver.observe(item));
    } else {
        revealItems.forEach((item) => item.classList.add("is-visible"));
    }

    /* Estado de envío del formulario -------------------------------------- */

    if (contactForm) {
        contactForm.addEventListener("submit", () => {
            if (!contactForm.checkValidity()) {
                return;
            }

            const submitButton = contactForm.querySelector(
                'button[type="submit"]'
            );

            if (!submitButton || submitButton.disabled) {
                return;
            }

            submitButton.disabled = true;
            submitButton.classList.add("is-sending");
            submitButton.innerHTML =
                'Enviando<span class="sending-dots" aria-hidden="true">…</span>';
        });

        /* Si el formulario vuelve con errores, llevar al usuario a la sección */

        if (contactForm.querySelector(".field-error span")) {
            const contactSection = document.getElementById("contacto");
            if (contactSection) {
                contactSection.scrollIntoView({
                    behavior: prefersReducedMotion ? "auto" : "smooth",
                    block: "start",
                });
            }
        }
    }

    /* Restaurar el botón si el navegador reutiliza la página desde caché --- */

    window.addEventListener("pageshow", (event) => {
        if (!event.persisted || !contactForm) {
            return;
        }

        const submitButton = contactForm.querySelector(
            'button[type="submit"]'
        );

        if (submitButton) {
            submitButton.disabled = false;
            submitButton.classList.remove("is-sending");
            submitButton.textContent = "Enviar mensaje ↗";
        }
    });
})();
