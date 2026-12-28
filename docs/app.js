(() => {
  // Mobile navigation popover + light fallback
  const menuToggle = document.getElementById("menu-toggle");
  const mobileNav = document.getElementById("mobile-nav");
  const supportsPopover = Object.hasOwn(HTMLElement.prototype, "popover");

  const closeMobileNav = () => {
    if (!mobileNav) return;
    if (supportsPopover) {
      if (mobileNav.matches(":popover-open")) mobileNav.hidePopover();
    } else {
      mobileNav.classList.remove(":popover-open");
      if (menuToggle) menuToggle.setAttribute("aria-expanded", "false");
    }
  };

  if (mobileNav && menuToggle) {
    if (supportsPopover) {
      mobileNav.addEventListener("toggle", (event) => {
        const isOpen = event.newState === "open";
        menuToggle.setAttribute("aria-expanded", String(isOpen));
        menuToggle.setAttribute("aria-label", isOpen ? "Close navigation menu" : "Open navigation menu");
      });
    } else {
      menuToggle.addEventListener("click", () => {
        const isOpen = mobileNav.classList.toggle(":popover-open");
        menuToggle.setAttribute("aria-expanded", String(isOpen));
      });
      mobileNav.querySelectorAll("[popovertargetaction='hide']").forEach((btn) => {
        btn.addEventListener("click", closeMobileNav);
      });
      document.addEventListener("keydown", (event) => {
        if (event.key === "Escape" && mobileNav.classList.contains(":popover-open")) closeMobileNav();
      });
    }
    mobileNav.querySelectorAll("a").forEach((a) => a.addEventListener("click", closeMobileNav));
  }

  // Accessible Tabs (Modern Web Guidance: selection follows focus + hidden="until-found" + keyboard fallback)
  document.querySelectorAll("[data-tabs]").forEach((root) => {
    const tabs = Array.from(root.querySelectorAll('[role="tab"]'));
    const panels = Array.from(root.querySelectorAll('[role="tabpanel"]'));

    const selectTab = (selected, moveFocus = false) => {
      tabs.forEach((tab, idx) => {
        const active = tab === selected;
        tab.setAttribute("aria-selected", String(active));
        tab.toggleAttribute("focusgroupstart", active);
        tab.tabIndex = active ? 0 : -1;
        const panel = panels[idx];
        if (panel) {
          if (active) {
            panel.hidden = false;
            panel.tabIndex = 0;
          } else {
            panel.hidden = "until-found";
            panel.removeAttribute("tabindex");
          }
        }
      });
      if (moveFocus) selected.focus();
      selected.scrollIntoView({ block: "nearest", inline: "nearest" });
    };

    tabs.forEach((tab, idx) => {
      tab.addEventListener("click", () => selectTab(tab, false));
      tab.addEventListener("keydown", (event) => {
        let nextIdx = -1;
        if (event.key === "ArrowRight") nextIdx = (idx + 1) % tabs.length;
        else if (event.key === "ArrowLeft") nextIdx = (idx - 1 + tabs.length) % tabs.length;
        else if (event.key === "Home") nextIdx = 0;
        else if (event.key === "End") nextIdx = tabs.length - 1;
        if (nextIdx >= 0) {
          event.preventDefault();
          selectTab(tabs[nextIdx], true);
        }
      });
    });

    panels.forEach((panel, idx) => {
      panel.addEventListener("beforematch", () => {
        if (tabs[idx]) selectTab(tabs[idx], false);
      });
    });
  });

  // Accessible Copy Button (Modern Web Guidance: Invoker Commands + CommandEvent fallback + VoiceOver repeat fix)
  const timers = new WeakMap();
  let lastMessage = "";

  const report = (button, ok) => {
    const tip = button.nextElementSibling;
    clearTimeout(timers.get(button));
    button.removeAttribute("data-copied");
    button.removeAttribute("data-failed");
    let message = ok ? "Copied" : "Copy failed";
    if (message === lastMessage) message += "\u00A0";
    lastMessage = message;
    if (tip) tip.textContent = "";
    void button.offsetWidth;
    button.setAttribute(ok ? "data-copied" : "data-failed", "");
    requestAnimationFrame(() => {
      if (tip) tip.textContent = message;
    });
    timers.set(
      button,
      setTimeout(() => {
        button.removeAttribute("data-copied");
        button.removeAttribute("data-failed");
        if (tip) tip.textContent = "";
      }, 2200),
    );
  };

  const legacyCopy = (text) => {
    const previousFocus = document.activeElement;
    const field = Object.assign(document.createElement("textarea"), { value: text });
    field.setAttribute("readonly", "");
    field.style.cssText = "position:fixed;inset-block-start:0;opacity:0";
    document.body.append(field);
    field.select();
    try {
      return document.execCommand("copy");
    } finally {
      field.remove();
      previousFocus?.focus?.({ preventScroll: true });
    }
  };

  const copyFromTarget = async (button, target) => {
    const text = target.matches("input, textarea") ? target.value : target.innerText.trim();
    if (!text) return;
    try {
      await navigator.clipboard.writeText(text);
      report(button, true);
    } catch {
      if (legacyCopy(text)) report(button, true);
      else report(button, false);
    }
  };

  if ("CommandEvent" in window) {
    document.addEventListener(
      "command",
      (event) => {
        if (event.command === "--copy" && event.source && event.target) {
          copyFromTarget(event.source, event.target);
        }
      },
      true,
    );
  } else {
    document.addEventListener("click", (event) => {
      if (event.defaultPrevented) return;
      const button = event.target.closest('button[command="--copy"]');
      if (!button) return;
      const target = document.getElementById(button.getAttribute("commandfor") || "");
      if (target) copyFromTarget(button, target);
    });
  }
})();
