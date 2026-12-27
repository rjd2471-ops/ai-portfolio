import { API_BASE } from "./config.js";

const sheet = document.getElementById("sheet");
const status = document.getElementById("status");
// Editing needs both the ?edit address and an admin login.
const isAdmin =
  new URLSearchParams(location.search).has("edit") &&
  Object.keys(localStorage).some((key) => /^sb-.*-auth-token$/.test(key));
// Two columns: sidebar on the left, main content on the right.
const side = document.createElement("aside");
const body = document.createElement("div");
body.className = "body";
sheet.append(side, body);

// Button to switch to a single column without the photo.
const plain = document.createElement("button");
plain.textContent = "Plain version";
plain.onclick = () => {
  const on = sheet.classList.toggle("plain");
  plain.textContent = on ? "Photo version" : "Plain version";
  checkLength();
};
document.querySelector(".toolbar").insertBefore(plain, status);

// Your list endpoints return 404 when empty.
async function get(path, empty = []) {
  const response = await fetch(API_BASE + path);
  if (response.status === 404) return empty;
  if (!response.ok) throw new Error(path);
  return response.json();
}

function el(tag, text, parent, className) {
  const node = document.createElement(tag);
  if (text) node.textContent = text;
  if (className) node.className = className;
  parent?.append(node);
  return node;
}

function link(url, parent, label) {
  if (!url?.startsWith("http")) return;
  el("a", label || url, parent).href = url;
}

const join = (parts, separator = " | ") => parts.filter(Boolean).join(separator);

function checkLength() {
  if (!isAdmin || innerWidth < 800) return;
  const onePage = 297 * 96 / 25.4; // A4 height in pixels
  status.textContent = sheet.scrollHeight > onePage + 2
    ? "Longer than one page. Remove items with ✕."
    : "Fits on one page. Check the print preview.";
}

function section(title, items, draw, parent = body) {
  if (!items.length) return;
  const box = el("section", "", parent);
  el("h2", title, box);
  for (const item of items) {
    const entry = el("div", "", box, "entry");
    draw(item, entry);
    const hide = el("button", "✕", entry, "hide");
    hide.title = "Leave out of this copy";
    hide.hidden = !isAdmin;
    hide.onclick = () => {
      entry.remove();
      if (!box.querySelector(".entry")) box.remove();
      checkLength();
    };
  }
}

async function build() {
  const [profile, education, skills, projects, experiences, achievements] = await Promise.all([
    get("/profile", null), get("/education"), get("/skills"),
    get("/projects"), get("/experiences"), get("/achievements"),
  ]);
  if (!profile) throw new Error("No profile");

  // Add technology names to each project.
  for (const project of projects) {
    const used = await get(`/projects/${encodeURIComponent(project.slug)}/skills`);
    project.tech = used.map((s) => s.name).join(", ");
  }

  document.title = `${profile.name} - Resume`;

  // Sidebar: photo, name and contact details.
  const photo = el("img", "", side, "photo");
  photo.alt = profile.name;
  photo.onload = checkLength;
  photo.onerror = () => photo.remove();
  photo.src = "assets/images/profile.webp";
  el("h1", profile.name, side);
  el("p", profile.headline, side);
  const contact = el("div", "", side, "contact");
  if (profile.location) el("span", profile.location, contact);
  if (profile.email) el("a", profile.email, contact).href = `mailto:${profile.email}`;
  link(profile.github_url, contact, "GitHub");
  link(profile.linkedin_url, contact, "LinkedIn");
  link(new URL("index.html", location.href).href, contact, "Portfolio");

  if (profile.bio) {
    el("h2", "Summary", body);
    el("p", profile.bio, body);
  }

  section("Education", education, (e, box) => {
    el("h3", e.institution, box);
    el("p", join([join([e.degree, e.field], ", "), join([e.start_year, e.end_year], " to "), e.score]), box, "meta");
  });

  // Skills go in the sidebar, grouped by category.
  const groups = {};
  for (const s of skills) (groups[s.category || "Other"] ||= []).push(s.name);
  section("Skills", Object.entries(groups), ([category, names], box) => {
    el("strong", `${category}: `, box);
    box.append(names.join(", "));
  }, side);

  section("Projects", projects, (p, box) => {
    el("h3", p.title, box);
    el("p", p.summary, box);
    if (p.tech) el("p", p.tech, box, "meta");
    const links = el("div", "", box, "contact");
    link(p.github_url, links, "GitHub");
    link(p.demo_url, links, "Live demo");
  });

  section("Experience", experiences, (x, box) => {
    el("h3", join([x.role, x.organization]), box);
    el("p", join([x.start_date, x.end_date], " to "), box, "meta");
    el("p", x.description, box);
  });

  section("Achievements", achievements, (a, box) => {
    el("h3", join([a.title, a.date]), box);
    el("p", a.description, box);
  });

  if (profile.resume_url?.startsWith("http")) {
    const pdf = document.getElementById("pdf");
    pdf.href = profile.resume_url;
    pdf.hidden = false;
  }
  status.textContent = "";
  document.getElementById("print").disabled = false;
  checkLength();
}

document.getElementById("print").onclick = () => print();
build().catch((error) => {
  console.error(error);
  status.textContent = "Could not load the résumé. Check the backend.";
});