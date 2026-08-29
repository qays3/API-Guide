const BASE = "/api/v1";
const TIMEOUT = 12000;
const cache = new Map();

export class ApiError extends Error {
  constructor(message, status) {
    super(message);
    this.name = "ApiError";
    this.status = status;
  }
}

async function load(path) {
  const controller = new AbortController();
  const timer = window.setTimeout(() => controller.abort(), TIMEOUT);

  try {
    const response = await fetch(BASE + path, {
      method: "GET",
      credentials: "omit",
      cache: "no-store",
      redirect: "error",
      referrerPolicy: "no-referrer",
      headers: { Accept: "application/json" },
      signal: controller.signal,
    });

    if (!response.ok) {
      const detail = response.status === 404 ? "Nothing exists at that address." : "The request failed.";
      throw new ApiError(detail, response.status);
    }

    return await response.json();
  } catch (error) {
    if (error instanceof ApiError) {
      throw error;
    }
    if (error.name === "AbortError") {
      throw new ApiError("The request took too long. Reload to try again.", 408);
    }
    throw new ApiError("The guide service is unreachable. Start the backend and reload.", 0);
  } finally {
    window.clearTimeout(timer);
  }
}

function request(path) {
  if (cache.has(path)) {
    return cache.get(path);
  }
  const pending = load(path);
  cache.set(path, pending);
  pending.catch(() => cache.delete(path));
  return pending;
}

export const api = {
  catalog: () => request("/catalog"),
  style: (slug) => request("/styles/" + encodeURIComponent(slug)),
  tools: () => request("/tools"),
  health: () => request("/health"),
};
