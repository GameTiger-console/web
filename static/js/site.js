document.addEventListener("DOMContentLoaded", () => {
  const toggle = document.querySelector("[data-menu-toggle]");
  const nav = document.querySelector("[data-mobile-nav]");
  if (toggle && nav) {
    toggle.addEventListener("click", () => {
      const isOpen = !nav.hasAttribute("hidden");
      nav.toggleAttribute("hidden", isOpen);
      toggle.setAttribute("aria-expanded", String(!isOpen));
    });
    document.addEventListener("keydown", (event) => {
      if (event.key === "Escape" && !nav.hasAttribute("hidden")) {
        nav.setAttribute("hidden", "");
        toggle.setAttribute("aria-expanded", "false");
        toggle.focus();
      }
    });
  }

  const sidebar = document.querySelector(".docs-sidebar");
  const sidebarToggle = document.querySelector("[data-sidebar-toggle]");
  if (sidebar && sidebarToggle) {
    let hasCurrentGroup = false;
    sidebar.querySelectorAll(".sidebar-group").forEach((group) => {
      const section = group.querySelector(".sidebar-section");
      const path = new URL(section.href).pathname;
      const current = window.location.pathname.startsWith(path);
      group.classList.toggle("is-current-group", current);
      if (current) hasCurrentGroup = true;
    });
    sidebar.classList.toggle("is-condensed", hasCurrentGroup);

    const mobile = window.matchMedia("(max-width: 720px)");
    const syncSidebar = () => {
      sidebar.classList.toggle("is-collapsed", mobile.matches);
      sidebarToggle.setAttribute("aria-expanded", String(!mobile.matches));
    };
    syncSidebar();
    mobile.addEventListener("change", syncSidebar);
    sidebarToggle.addEventListener("click", () => {
      const collapsed = sidebar.classList.toggle("is-collapsed");
      sidebarToggle.setAttribute("aria-expanded", String(!collapsed));
    });

    const filterWrap = sidebar.querySelector("[data-sidebar-filter-wrap]");
    const filter = sidebar.querySelector("[data-sidebar-filter]");
    if (filterWrap && filter) {
      filterWrap.removeAttribute("hidden");
      filter.addEventListener("input", () => {
        const query = filter.value.trim().toLocaleLowerCase();
        sidebar.classList.toggle("is-filtering", query.length > 0);
        sidebar.querySelectorAll(".sidebar-group").forEach((group) => {
          const section = group.querySelector(".sidebar-section");
          const sectionMatches = section.textContent.toLocaleLowerCase().includes(query);
          let visiblePages = 0;
          group.querySelectorAll(".sidebar-pages li").forEach((item) => {
            const matches = sectionMatches || item.textContent.toLocaleLowerCase().includes(query);
            item.hidden = !matches;
            if (matches) visiblePages += 1;
          });
          group.hidden = !sectionMatches && visiblePages === 0;
        });
      });
    }
  }

  document.querySelectorAll(".top-nav a, .mobile-nav a").forEach((link) => {
    const section = new URL(link.href).pathname;
    if (section !== "/" && window.location.pathname.startsWith(section) && !link.classList.contains("nav-github")) {
      link.setAttribute("aria-current", "page");
    }
  });
});
