import { createClient } from "https://cdn.jsdelivr.net/npm/@supabase/supabase-js@2/+esm";

import { API_BASE } from "./config.js";
const API = `${API_BASE}/admin`;;
// Use the PUBLISHABLE key here, never the secret key.
export const supabase = createClient("https://djluvloiwdvulvmdumdo.supabase.co", "sb_publishable_WiXmkTHVwr8B-fGSbWQmIg_0WaaTByo");
const $ = (id) => document.getElementById(id);

export async function api(path, options = {}) {
  const { data } = await supabase.auth.getSession();
  const response = await fetch(API + path, {
    ...options,
        headers: { Authorization: `Bearer ${data.session?.access_token}`, ...options.headers },
  });
  const body = await response.json().catch(() => ({}));
  if (!response.ok) throw new Error(body.detail || "Request failed");
  return body;
}

async function showFiles() {
  const files = await api("/files");
  $("files").replaceChildren(...files.map((file) => {
    const item = document.createElement("li");
    const date = new Date(file.created_at).toLocaleDateString("en-IN");
    item.append(`${file.file_name} (${Math.ceil(file.file_size / 1024)} KB, ${date}) `);

    const open = document.createElement("button");
    open.textContent = "Open";
    open.onclick = async () => {
      const tab = window.open();
      tab.opener = null;
      tab.location = (await api(`/files/${file.id}/url`)).url;
    };

    const remove = document.createElement("button");
    remove.textContent = "Delete";
    remove.onclick = async () => {
      if (!confirm(`Delete ${file.file_name}?`)) return;
      try {
        await api(`/files/${file.id}`, { method: "DELETE" });
        $("status").textContent = "Deleted.";
        await showFiles();
      } catch (error) {
        $("status").textContent = error.message;
      }
    };

    item.append(open, " ", remove);
    return item;
  }));
}
async function render() {
  const { data } = await supabase.auth.getSession();
  $("login").hidden = Boolean(data.session);
  $("panel").hidden = !data.session;
  if (data.session) await showFiles().catch((e) => ($("status").textContent = e.message));
}

$("login").onsubmit = async (event) => {
  event.preventDefault();
  const { error } = await supabase.auth.signInWithPassword({
    email: $("email").value,
    password: $("password").value,
  });
  $("status").textContent = error ? error.message : "";
  await render();
};

$("upload").onsubmit = async (event) => {
  event.preventDefault();
  const body = new FormData();
  body.append("file", $("file").files[0]);
  $("status").textContent = "Uploading…";
  try {
    await api("/files", { method: "POST", body });
    $("status").textContent = "Uploaded.";
    $("upload").reset();
    await showFiles();
  } catch (error) {
    $("status").textContent = error.message;
  }
};

$("logout").onclick = async () => {
  await supabase.auth.signOut();
  await render();
};

render();