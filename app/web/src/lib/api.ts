// app/web/src/lib/api.ts
type HttpMethod = "GET" | "POST" | "PUT" | "PATCH" | "DELETE";

interface FetchJsonOptions<TBody = unknown> {
  method?: HttpMethod;
  body?: TBody;
  headers?: Record<string, string>;
  credentials?: RequestCredentials;
  signal?: AbortSignal;
}

export async function apiJson<TResponse = unknown, TBody = unknown>(
  path: string,
  opts: FetchJsonOptions<TBody> = {}
): Promise<TResponse> {
  const url = path.startsWith("/")
    ? `/backend${path}`
    : `/backend/${path}`;

  const {
    method = "GET",
    body,
    headers = {},
    credentials = "omit",
    signal,
  } = opts;

  const isJson = body != null && !(body instanceof FormData);

  const res = await fetch(url, {
    method,
    headers: isJson
      ? { "Content-Type": "application/json", ...headers }
      : headers,
    body: isJson ? JSON.stringify(body) : (body as any),
    credentials,
    signal,
    cache: "no-store",
  });

  if (!res.ok) {
    const text = await res.text().catch(() => "");
    throw new Error(
      `API ${method} ${url} failed: ${res.status} ${res.statusText}\n${text}`
    );
  }

  const type = res.headers.get("content-type") || "";
  if (type.includes("application/json")) {
    return res.json() as Promise<TResponse>;
  }
  return res.text() as unknown as TResponse;
}

export const apiGet = <T = unknown>(path: string, opts?: Omit<FetchJsonOptions, "method">) =>
  apiJson<T>(path, { ...opts, method: "GET" });