import type { Lookbook, Product, RecommendResponse } from "../types";

async function post<T>(path: string, body: unknown): Promise<T> {
  const res = await fetch(path, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
  });
  if (!res.ok) throw new Error(`${res.status} ${res.statusText}`);
  return res.json() as Promise<T>;
}

async function get<T>(path: string): Promise<T> {
  const res = await fetch(path);
  if (!res.ok) throw new Error(`${res.status} ${res.statusText}`);
  return res.json() as Promise<T>;
}

export interface RecommendParams {
  text?: string;
  image_caption?: string;
  limit?: number;
  max_price?: number | null;
  categories?: string[] | null;
}

export const api = {
  recommend: (params: RecommendParams) =>
    post<RecommendResponse>("/api/recommend", { limit: 12, ...params }),

  catalog: (limit = 24, category?: string) =>
    get<Product[]>(
      `/api/catalog?limit=${limit}${category ? `&category=${encodeURIComponent(category)}` : ""}`,
    ),

  categories: () => get<string[]>("/api/categories"),

  createLookbook: (title: string, productIds: string[], note?: string) =>
    post<Lookbook>("/api/lookbook", {
      title,
      product_ids: productIds,
      note: note ?? null,
    }),

  health: () => get<Record<string, unknown>>("/api/health"),
};
