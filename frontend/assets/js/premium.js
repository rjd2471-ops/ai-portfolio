import "./chat.js";

import { API_BASE } from "./config.js";
const API = API_BASE;

const style = document.createElement("link");
style.rel = "stylesheet";
style.href = new URL("../css/premium.css", import.meta.url);
document.head.append(style);

// Contact buttons in the hero.
const intro = document.querySelector(".hero > div");
if (intro) {
  const row = document.createElement("div");
  row.className = "links hero-links";
  intro.append(row);

  const ask = document.createElement("button");
  ask.textContent = "Ask my AI";
  ask.onclick = () => document.dispatchEvent(new Event("open-chat"));
  row.append(ask);

  fetch(`${API}/profile`)
    .then((r) => (r.ok ? r.json() : null))
    .then((p) => {
      const links = { GitHub: p?.github_url, LinkedIn: p?.linkedin_url, "Résumé": p?.resume_url };
      for (const [label, url] of Object.entries(links)) {
        if (!url?.startsWith("http")) continue;
        const a = document.createElement("a");
        a.textContent = label;
        a.href = url;
        a.target = "_blank";
        a.rel = "noopener";
        row.append(a);
      }
            if (p?.email) {
        const mail = document.createElement("a");
        mail.textContent = p.email;
        mail.href = `mailto:${p.email}`;
        row.append(mail);
      }
    })
    .catch(() => {});

  // The portrait drifts slightly with the cursor.
  const photo = document.querySelector(".hero img");
  if (photo && !matchMedia("(prefers-reduced-motion: reduce)").matches) {
    addEventListener("pointermove", (e) => {
      photo.style.translate = `${(e.clientX / innerWidth - 0.5) * 14}px ${(e.clientY / innerHeight - 0.5) * 14}px`;
    });
  }
}

// Add technology tags to each project card as it appears.
async function addTags() {
  for (const link of document.querySelectorAll('.item a[href*="?slug="][href*="projects.html"]')) {
    const card = link.closest(".item");
    if (card.dataset.tagged) continue;
    card.dataset.tagged = "yes";
    const slug = new URL(link.href).searchParams.get("slug");
    const response = await fetch(`${API}/projects/${encodeURIComponent(slug)}/skills`).catch(() => null);
    if (!response?.ok) continue;
    const tags = document.createElement("div");
    tags.className = "tags";
    for (const skill of await response.json()) {
      const tag = document.createElement("span");
      tag.textContent = skill.name;
      tags.append(tag);
    }
    link.parentElement.before(tags);
  }
}
new MutationObserver(addTags).observe(document.querySelector("main"), { childList: true, subtree: true });