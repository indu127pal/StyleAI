export interface Product {
  id: string;
  name: string;
  brand: string;
  category: string;
  color: string;
  style: string;
  season: string;
  price: number;
  currency: string;
  image: string;
  tags: string[];
  description: string;
}

export interface ScoredProduct extends Product {
  score: number;
}

export interface StyleProfile {
  summary: string;
  occasion: string;
  aesthetics: string[];
  colors: string[];
  garments: string[];
  keywords: string[];
  search_query: string;
}

export interface RecommendResponse {
  profile: StyleProfile;
  source: "anthropic" | "heuristic";
  results: ScoredProduct[];
}

export interface Lookbook {
  id: string;
  title: string;
  note: string | null;
  caption: string;
  share_url: string;
  products: Product[];
  total_price: number;
  currency: string;
}
