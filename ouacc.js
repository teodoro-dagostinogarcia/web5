document.addEventListener("DOMContentLoaded", function () {
    const nav = document.getElementById("main-nav");
    const toggle = document.querySelector(".nav-toggle");
    const groups = document.querySelectorAll(".nav-group");

    function closeGroups() {
        groups.forEach(function (group) {
            group.classList.remove("is-open");
            group.classList.add("is-dismissed");
            const button = group.querySelector(".nav-caret");
            if (button) button.setAttribute("aria-expanded", "false");
        });
    }

    if (nav && !nav.querySelector(".nav-book")) {
        const bookingLink = document.createElement("a");
        bookingLink.className = "nav-book";
        bookingLink.href = "https://croquetbooking.com/book/index.php?view=day&area=1&room=1&site=53";
        bookingLink.textContent = "Book a court";
        nav.insertBefore(bookingLink, nav.querySelector(".nav-join") || null);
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
        group.addEventListener("pointerenter", function () {
            group.classList.remove("is-dismissed");
        });
        group.addEventListener("focusin", function () {
            group.classList.remove("is-dismissed");
        });
        button.addEventListener("click", function (event) {
            event.preventDefault();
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
            if (toggle && nav && nav.classList.contains("is-open")) {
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

    // Make images lazy by default, except the brand mark (logo) which should load eagerly.
    document.querySelectorAll('img').forEach(function(img){
        if (!img.hasAttribute('loading') && !img.classList.contains('brand-mark')) {
            img.setAttribute('loading', 'lazy');
        }
    });
});
