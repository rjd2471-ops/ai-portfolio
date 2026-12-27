import "./premium.js";
const API = "http://127.0.0.1:8000/api/v1"; // change when you deploy
const ROOT = new URL("../../", import.meta.url);
const main = document.querySelector("main");
const page = main.dataset.page;
const params = new URLSearchParams(location.search);

// Your list endpoints answer 404 when empty, so treat that as "no data".
async function get(path, empty = []) {
  const response = await fetch(API + path);
  if (response.status === 404) return empty;
  if (!response.ok) throw new Error(`Request failed: ${response.status}`);
  return response.json();
}

// textContent keeps database text from running as HTML.
function el(tag, text, parent, className) {
  const node = document.createElement(tag);
  if (text) node.textContent = text;
  if (className) node.className = className;
  parent?.append(node);
  return node;
}

function link(label, url, parent) {
  if (!url || !/^https?:\/\//.test(url)) return;
  el("a", label, parent).href = url;
}

function section(title, items, draw) {
  el("h2", title, main);
  if (!items.length) return el("p", "Nothing published yet.", main, "muted");
  const grid = el("div", "", main, "grid");
  items.forEach((item) => draw(item, el("article", "", grid, "item")));
}

function layout() {
  
  const header = document.createElement("header");
  el("a", "Rajveer Dukiya", header).href = new URL("index.html", ROOT);
  const nav = el("nav", "", header);
  const icon = el("link", "", document.head);
  icon.rel = "icon";
  icon.href = new URL("assets/images/favicon.svg", ROOT);
  for (const name of ["about", "projects", "skills", "blog", "achievements", "contact"]) {
    const a = el("a", name[0].toUpperCase() + name.slice(1), nav);
    a.href = new URL(`pages/${name}.html`, ROOT);
    if (name === page) a.setAttribute("aria-current", "page");
  }

  // Résumé sits in frontend/, not in pages/, so it is added separately.
  el("a", "Résumé", nav).href = new URL("resume.html", ROOT);

  document.body.prepend(header);
  el("footer", "Rajveer Dukiya, Data Science and AI, IIT Bhilai", document.body);
  get("/posts")
  .then((posts) => {
    if (!posts.length) header.querySelector('a[href$="blog.html"]')?.remove();
  })
  .catch(() => {});
}

function drawProject(project, card) {
  if (project.image_url) {
    const img = el("img", "", card);
    img.src = project.image_url;
    img.alt = `${project.title} screenshot`;
    img.loading = "lazy";
  }
  el("h3", project.title, card);
  el("p", project.summary, card, "muted");
  const links = el("div", "", card, "links");
  el("a", "View details", links).href =
    new URL(`pages/projects.html?slug=${encodeURIComponent(project.slug)}`, ROOT);
  link("GitHub", project.github_url, links);
  link("Demo", project.demo_url, links);
}

function drawDust() {
  if (matchMedia("(prefers-reduced-motion: reduce)").matches) return;
  const canvas = document.querySelector("canvas");
  const ctx = canvas.getContext("2d");
  const dots = Array.from({ length: 90 }, () => ({ x: Math.random(), y: Math.random(), s: Math.random() + 0.2 }));
  (function frame() {
    canvas.width = canvas.clientWidth;
    canvas.height = canvas.clientHeight;
    ctx.fillStyle = "#93c5fd88";
    for (const d of dots) {
      d.y = (d.y - d.s * 0.0004 + 1) % 1;
      ctx.fillRect(d.x * canvas.width, d.y * canvas.height, d.s * 2, d.s * 2);
    }
    requestAnimationFrame(frame);
  })();
}

const pages = {
  async home() {
    drawDust();
    const profile = await get("/profile", null);
    if (profile) {
      for (const key of ["name", "headline", "bio"]) {
        if (profile[key]) document.querySelector(`#${key}`).textContent = profile[key];
      }
    }
    section("Projects", (await get("/projects")).slice(0, 3), drawProject);
  },

  async about() {
    const profile = await get("/profile", null);
    el("h1", "About", main);
    el("p", profile?.bio, main, "muted");
    section("Education", await get("/education"), (e, card) => {
      el("h3", e.institution, card);
      el("p", [e.degree, e.field].filter(Boolean).join(", "), card);
      el("p", [e.start_year, e.end_year].filter(Boolean).join(" to "), card, "muted");
      el("p", e.description, card, "muted");
    });
    section("Experience", await get("/experiences"), (x, card) => {
      el("h3", x.role, card);
      el("p", x.organization, card);
      el("p", [x.start_date, x.end_date].filter(Boolean).join(" to "), card, "muted");
      el("p", x.description, card, "muted");
    });
  },

  async projects() {
    const projects = await get("/projects");
    const slug = params.get("slug");
    if (slug) {
      const project = projects.find((p) => p.slug === slug);
      if (!project) return el("p", "Project not found.", main);
      el("h1", project.title, main);
      el("p", project.description || project.summary, main, "content");
      const links = el("div", "", main, "links");
      link("GitHub", project.github_url, links);
      link("Demo", project.demo_url, links);
      const skills = await get(`/projects/${encodeURIComponent(slug)}/skills`);
      return section("Built with", skills, (s, card) => el("h3", s.name, card));
    }
    el("h1", "Projects", main);
    const search = el("input", "", main);
    search.type = "search";
    search.placeholder = "Search projects";
    search.setAttribute("aria-label", "Search projects");
    const grid = el("div", "", main, "grid");
    const show = () => {
      const term = search.value.toLowerCase();
      const found = projects.filter((p) => `${p.title} ${p.summary || ""}`.toLowerCase().includes(term));
      grid.replaceChildren();
      if (!found.length) el("p", "No projects found.", grid, "muted");
      found.forEach((p) => drawProject(p, el("article", "", grid, "item")));
    };
    search.addEventListener("input", show);
    show();
  },

  async skills() {
    el("h1", "Skills", main);
    const skills = await get("/skills");
    if (!skills.length) return el("p", "Nothing published yet.", main, "muted");
    const groups = Object.groupBy(skills, (s) => s.category || "Other");
    for (const [category, list] of Object.entries(groups)) {
      section(category, list, (s, card) => el("h3", s.name, card));
    }
  },

  async blog() {
    const slug = params.get("slug");
    if (slug) {
      const post = await get(`/posts/${encodeURIComponent(slug)}`, null);
      if (!post) return el("p", "Post not found.", main);
      el("h1", post.title, main);
      const minutes = Math.max(1, Math.ceil((post.content || "").split(/\s+/).length / 200));
      el("p", `${minutes} min read`, main, "muted");
      return el("div", post.content, main, "content");
    }
    el("h1", "Blog", main);
    section("Latest posts", await get("/posts"), (post, card) => {
      el("h3", post.title, card);
      if (post.published_at) el("p", new Date(post.published_at).toLocaleDateString("en-IN"), card, "muted");
      el("p", post.summary, card);
      el("a", "Read post", card).href = `?slug=${encodeURIComponent(post.slug)}`;
    });
  },

  async achievements() {
    el("h1", "Achievements", main);
    section("Milestones", await get("/achievements"), (a, card) => {
      el("h3", a.title, card);
      el("p", a.date, card, "muted");
      el("p", a.description, card);
      link("View credential", a.credential_url, card);
    });
  },

  async contact() {
    el("h1", "Contact", main);
    const profile = await get("/profile", null);
    const links = el("div", "", main, "links");
    link("GitHub", profile?.github_url, links);
    link("LinkedIn", profile?.linkedin_url, links);
    link("Résumé", profile?.resume_url, links);
    if (profile?.email) el("a", profile.email, links).href = `mailto:${profile.email}`;
    if (!links.children.length) el("p", "Contact links are not published yet.", links, "muted");
  },
};

layout();

const slow = setTimeout(() => {
  el("p", "Waking up the server. This can take up to a minute…", main, "muted slow");
}, 4000);

pages[page]()
  .catch((error) => {
    console.error(error);
    el("p", "Could not load data. Please try again shortly.", main, "muted");
  })
  .finally(() => {
    clearTimeout(slow);
    document.querySelector(".slow")?.remove();
  });