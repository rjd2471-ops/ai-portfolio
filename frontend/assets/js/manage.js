import { api, supabase } from "./admin.js";

const SECTIONS = {
  projects: ["title", "slug", "summary:area", "description:area", "github_url", "demo_url", "image_url", "status:status"],
  skills: ["name", "category", "proficiency", "display_order:number"],
  education: ["institution", "degree", "field", "start_year:number", "end_year:number", "score", "description:area"],
  achievements: ["title", "description:area", "date:date", "credential_url"],
  profile: ["name", "headline", "bio:area", "email", "location", "github_url", "linkedin_url", "resume_url"],
};
const root = document.getElementById("manage");
const status = document.getElementById("status");

function make(tag, props = {}, parent) {
  const node = Object.assign(document.createElement(tag), props);
  parent?.append(node);
  return node;
}

async function run(task) {
  try { await task(); } catch (error) { status.textContent = error.message; }
}

const send = (path, method, body) =>
  api(path, { method, headers: { "Content-Type": "application/json" }, body: JSON.stringify(body) });

async function open(section) {
  const items = await api(`/content/${section}`);
  root.querySelector("#editor")?.remove();
  const editor = make("div", { id: "editor" }, root);
  make("h2", { textContent: section }, editor);
  if (section !== "profile") {
    make("button", { textContent: "Add new", onclick: () => run(() => edit(section, {})) }, editor);
  }
  for (const item of items) {
    const row = make("p", {}, editor);
    row.append(`${item.title || item.name || item.institution} ${item.status ? `[${item.status}]` : ""} `);
    make("button", { textContent: "Edit", onclick: () => run(() => edit(section, item)) }, row);
    if (section === "profile") continue;
    make("button", {
      textContent: "Delete",
      onclick: () => run(async () => {
        if (!confirm("Delete this item?")) return;
        await api(`/content/${section}/${item.id}`, { method: "DELETE" });
        await open(section);
      }),
    }, row);
  }
}

async function edit(section, item) {
  const editor = root.querySelector("#editor");
  editor.querySelector("form")?.remove();
  const form = make("form", {}, editor);

  for (const field of SECTIONS[section]) {
    const [name, type = "text"] = field.split(":");
    const label = make("label", { textContent: name.replaceAll("_", " ") }, form);
    let input;
    if (type === "area") input = make("textarea", { rows: 5 }, label);
    else if (type === "status") {
      input = make("select", {}, label);
      for (const value of ["draft", "published"]) make("option", { value, textContent: value }, input);
    } else input = make("input", { type }, label);
    input.name = name;
    input.value = item[name] ?? (type === "status" ? "draft" : "");
  }

  const boxes = [];
  if (section === "projects") {
    const picker = make("label", { textContent: "Screenshot " }, form);
    const file = make("input", { type: "file", accept: ".png,.jpg,.jpeg,.webp" }, picker);
    file.onchange = () => run(async () => {
      const body = new FormData();
      body.append("file", file.files[0]);
      status.textContent = "Uploading image…";
      form.elements.image_url.value = (await api("/content/upload-image", { method: "POST", body })).url;
      status.textContent = "Image ready. Press Save.";
    });

    const linked = item.id ? await api(`/content/projects/${item.id}/skills`) : [];
    const set = make("fieldset", {}, form);
    make("legend", { textContent: "Skills used" }, set);
    for (const skill of await api("/content/skills")) {
      const label = make("label", {}, set);
      boxes.push(make("input", { type: "checkbox", value: skill.id, checked: linked.includes(skill.id) }, label));
      label.append(` ${skill.name}`);
    }
  }

  make("button", { textContent: "Save" }, form);
  form.onsubmit = (event) => {
    event.preventDefault();
    run(async () => {
      const data = Object.fromEntries(new FormData(form));
      if (section === "projects" && !data.slug) {
        data.slug = data.title.toLowerCase().replace(/[^a-z0-9]+/g, "-").replace(/^-|-$/g, "");
      }
      const path = `/content/${section}` + (item.id ? `/${item.id}` : "");
      const saved = await send(path, item.id ? "PUT" : "POST", data);
      item.id = saved.id; // a retry now updates instead of adding twice
      if (section === "projects") {
        await send(`/content/projects/${saved.id}/skills`, "PUT", boxes.filter((b) => b.checked).map((b) => b.value));
      }
      await open(section);
      status.textContent = "Saved.";
    });
  };
}

let started = false;
supabase.auth.onAuthStateChange((event, session) => {
  if (!session || started) return;
  started = true;
  for (const section of Object.keys(SECTIONS)) {
    make("button", { textContent: section, onclick: () => run(() => open(section)) }, root);
  }
});