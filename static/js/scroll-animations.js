document.documentElement.classList.add(
    "reveal-enabled"
);


function startScrollAnimations() {
    const sections = document.querySelectorAll(
        ".reveal-section"
    );

    if (sections.length === 0) {
        return;
    }


    /*
     * Задаём последовательную задержку
     * стандартным карточкам.
     */
    sections.forEach((section) => {
        const groups = section.querySelectorAll(
            "[data-reveal-stagger]"
        );

        groups.forEach((group) => {
            const items = Array.from(
                group.children
            );

            items.forEach((item, index) => {
                const delay =
                    200 + index * 160;

                item.style.setProperty(
                    "--reveal-delay",
                    `${delay}ms`
                );
            });
        });
    });


    const reducedMotion =
        window.matchMedia(
            "(prefers-reduced-motion: reduce)"
        ).matches;


    if (
        reducedMotion ||
        !("IntersectionObserver" in window)
    ) {
        sections.forEach((section) => {
            section.classList.add(
                "is-visible"
            );
        });

        return;
    }


    const observer =
        new IntersectionObserver(
            (entries) => {
                entries.forEach((entry) => {
                    if (!entry.isIntersecting) {
                        return;
                    }

                    entry.target.classList.add(
                        "is-visible"
                    );

                    observer.unobserve(
                        entry.target
                    );
                });
            },
            {
                threshold: 0.12,
                rootMargin: "0px 0px -45px 0px",
            }
        );


    requestAnimationFrame(() => {
        requestAnimationFrame(() => {
            sections.forEach((section) => {
                observer.observe(section);
            });
        });
    });
}


if (document.readyState === "loading") {
    document.addEventListener(
        "DOMContentLoaded",
        startScrollAnimations
    );
} else {
    startScrollAnimations();
}

