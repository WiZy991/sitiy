import type { Paginated } from "./types";
import { messageFromApi } from "./errors";

const SERVER_API = process.env.API_INTERNAL_URL || "http://127.0.0.1:8000";

export async function serverGet<T>(path: string): Promise<T> {
  const response = await fetch(`${SERVER_API}${path}`, { cache: "no-store" });
  if (!response.ok) {
    throw new Error("Не удалось загрузить данные магазина");
  }
  return response.json();
}

export async function serverList<T>(path: string): Promise<Paginated<T> | T[]> {
  return serverGet(path);
}

function cookie(name: string) {
  if (typeof document === "undefined") return "";
  const match = document.cookie.split("; ").find((row) => row.startsWith(`${name}=`));
  return match ? decodeURIComponent(match.split("=")[1]) : "";
}

export async function ensureCsrf() {
  await fetch("/api/v1/auth/csrf/", { credentials: "include", cache: "no-store" });
}

export async function clientApi<T>(path: string, init: RequestInit = {}): Promise<T> {
  const method = (init.method || "GET").toUpperCase();
  if (method !== "GET") {
    await ensureCsrf();
  }
  const headers = new Headers(init.headers);
  if (!(init.body instanceof FormData) && !headers.has("Content-Type") && init.body) {
    headers.set("Content-Type", "application/json");
  }
  const csrf = cookie("csrftoken");
  if (csrf) headers.set("X-CSRFToken", csrf);
  let response: Response;
  try {
    response = await fetch(`/api/v1${path}`, {
      ...init,
      headers,
      credentials: "include",
      cache: "no-store",
    });
  } catch {
    throw new Error("Нет связи с магазином. Проверьте интернет и попробуйте ещё раз.");
  }
  const data = await response.json().catch(() => ({}));
  if (!response.ok) {
    throw new Error(messageFromApi(data, "Не получилось выполнить действие. Попробуйте ещё раз."));
  }
  return data as T;
}

export function guestFavorites(): number[] {
  if (typeof window === "undefined") return [];
  try {
    return JSON.parse(localStorage.getItem("sitiy_favorites") || "[]");
  } catch {
    return [];
  }
}

export function setGuestFavorites(ids: number[]) {
  localStorage.setItem("sitiy_favorites", JSON.stringify(ids));
}
