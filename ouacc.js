document.addEventListener("DOMContentLoaded", function () {
    const nav = document.getElementById("main-nav");
    const toggle = document.querySelector(".nav-toggle");
    const groups = document.querySelectorAll(".nav-group");
    const compactMenu = window.matchMedia("(max-width: 1100px)");

    function closeGroups() {
        groups.forEach(function (group) {
            group.classList.remove("is-open");
            group.classList.add("is-dismissed");
            const button = group.querySelector(".nav-caret");
            if (button) button.setAttribute("aria-expanded", "false");
        });
    }

    document.querySelectorAll('img[src*="images/partners/"]').forEach(function (logo) {
        if (logo.closest("a")) return;
        const source = logo.getAttribute("src");
        const prefix = source.split("images/partners/")[0];
        const link = document.createElement("a");
        link.className = "sponsor-link";
        link.href = prefix + "partnerships.html";
        logo.parentNode.insertBefore(link, logo);
        link.appendChild(logo);
    });

    if (toggle && nav) {
        toggle.addEventListener("click", function () {
            const open = toggle.getAttribute("aria-expanded") === "true";
            toggle.setAttribute("aria-expanded", String(!open));
            nav.classList.toggle("is-open", !open);
            if (open) closeGroups();
        });
    }

    groups.forEach(function (group, index) {
        const button = group.querySelector(".nav-caret");
        const menu = group.querySelector(".dropdown-menu");
        if (!button || !menu) return;
        menu.id = "nav-submenu-" + index;
        button.setAttribute("aria-controls", menu.id);
        // A short grace period lets the pointer travel diagonally into the menu.
        let closeTimer = null;
        group.addEventListener("pointerenter", function (event) {
            if (compactMenu.matches || event.pointerType === "touch") return;
            clearTimeout(closeTimer);
            groups.forEach(function (other) {
                if (other === group) return;
                other.classList.remove("is-open");
                other.classList.add("is-dismissed");
                const otherButton = other.querySelector(".nav-caret");
                if (otherButton) otherButton.setAttribute("aria-expanded", "false");
            });
            group.classList.remove("is-dismissed");
            group.classList.add("is-open");
            button.setAttribute("aria-expanded", "true");
        });
        group.addEventListener("pointerleave", function (event) {
            if (compactMenu.matches || event.pointerType === "touch") return;
            clearTimeout(closeTimer);
            closeTimer = setTimeout(function () {
                if (group.matches(":hover") || group.contains(document.activeElement)) return;
                group.classList.remove("is-open");
                group.classList.add("is-dismissed");
                button.setAttribute("aria-expanded", "false");
            }, 260);
        });
        group.addEventListener("focusin", function () {
            group.classList.remove("is-dismissed");
        });
        group.addEventListener("focusout", function (event) {
            if (!group.contains(event.relatedTarget)) {
                group.classList.remove("is-open");
                group.classList.add("is-dismissed");
                button.setAttribute("aria-expanded", "false");
            }
        });
        button.addEventListener("click", function (event) {
            event.preventDefault();
            // A mouse click on a caret already opened by hover should keep the menu open.
            if (!compactMenu.matches && event.detail > 0 && event.pointerType !== "touch" && group.matches(":hover")) {
                group.classList.remove("is-dismissed");
                group.classList.add("is-open");
                button.setAttribute("aria-expanded", "true");
                return;
            }
            const open = group.classList.contains("is-open");
            closeGroups();
            if (!open) {
                group.classList.remove("is-dismissed");
                group.classList.add("is-open");
                button.setAttribute("aria-expanded", "true");
            }
        });
    });

    document.addEventListener("click", function (event) {
        if (!event.target.closest(".nav-group")) closeGroups();
        if (nav && toggle && !event.target.closest(".nav-shell")) {
            nav.classList.remove("is-open");
            toggle.setAttribute("aria-expanded", "false");
        }
    });

    document.addEventListener("keydown", function (event) {
        if (event.key === "Escape") {
            const activeGroup = document.activeElement.closest(".nav-group");
            if (activeGroup && activeGroup.classList.contains("is-open")) {
                event.preventDefault();
                closeGroups();
                activeGroup.querySelector(".nav-caret").focus();
                return;
            } else if (toggle && nav && nav.classList.contains("is-open")) {
                toggle.focus();
            } else if (activeGroup) {
                activeGroup.querySelector(".nav-caret").focus();
            }
            closeGroups();
            if (toggle && nav) {
                toggle.setAttribute("aria-expanded", "false");
                nav.classList.remove("is-open");
            }
        }
    });

    // Close the compact disclosure once keyboard focus moves back into the page.
    const navShell = document.querySelector(".nav-shell");
    if (navShell) navShell.addEventListener("focusout", function (event) {
        if (!event.relatedTarget || navShell.contains(event.relatedTarget)) return;
        closeGroups();
        if (nav && toggle) {
            nav.classList.remove("is-open");
            toggle.setAttribute("aria-expanded", "false");
        }
    });

    // Only advertise scrolling when a table actually exceeds its container.
    const tableRegions = document.querySelectorAll(".table-scroll");
    tableRegions.forEach(function (region) {
        const hint = document.createElement("p");
        hint.className = "table-scroll-hint";
        hint.textContent = "Scroll sideways to see all columns.";
        hint.hidden = true;
        region.before(hint);
        function updateOverflow() {
            const overflows = region.scrollWidth > region.clientWidth + 1;
            hint.hidden = !overflows;
            region.classList.toggle("has-overflow", overflows);
        }
        if (window.ResizeObserver) {
            const observer = new ResizeObserver(updateOverflow);
            observer.observe(region);
            const table = region.querySelector("table");
            if (table) observer.observe(table);
        } else window.addEventListener("resize", updateOverflow, { passive: true });
        updateOverflow();
    });

    // Keep hash links usable when their destination is inside a collapsed record.
    function revealAnchor() {
        let id;
        try { id = decodeURIComponent(location.hash.slice(1)); } catch (_) { return; }
        const target = id && document.getElementById(id);
        if (!target) return;
        let parent = target.parentElement;
        while (parent) {
            if (parent.tagName === "DETAILS") parent.open = true;
            parent = parent.parentElement;
        }
    }
    revealAnchor();
    window.addEventListener("hashchange", revealAnchor);

    // A menu opened on a phone should not remain expanded after a breakpoint change.
    compactMenu.addEventListener("change", function () {
        if (toggle && nav) {
            toggle.setAttribute("aria-expanded", "false");
            nav.classList.remove("is-open");
        }
        closeGroups();
    });

    // Give the sticky header a shadow once the page has scrolled.
    const header = document.querySelector(".site-header");
    if (header) {
        const onScroll = function () { header.classList.toggle("is-scrolled", window.scrollY > 8); };
        onScroll();
        window.addEventListener("scroll", onScroll, { passive: true });
    }

    // Make images lazy by default, except the brand mark (logo) which should load eagerly.
    document.querySelectorAll('img').forEach(function(img){
        if (!img.hasAttribute('loading') && !img.classList.contains('brand-mark')) {
            img.setAttribute('loading', 'lazy');
        }
    });
});
