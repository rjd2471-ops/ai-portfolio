const local = ["localhost", "127.0.0.1"].includes(location.hostname);

export const API_BASE = local
  ? "http://127.0.0.1:8000/api/v1"
  : "https://YOUR-BACKEND.onrender.com/api/v1"; // change after deploying