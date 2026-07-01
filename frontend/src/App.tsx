import { useEffect, useState } from "react";
import { api } from "./api/client";
import { ComparisonDrawer } from "./components/ComparisonDrawer";
import { LookbookModal } from "./components/LookbookModal";
import { ProductCard } from "./components/ProductCard";
import { ProfileBadge } from "./components/ProfileBadge";
import { StyleInput } from "./components/StyleInput";
import { WishlistDrawer } from "./components/WishlistDrawer";
import { useStore } from "./context/StoreContext";
import type { Product, RecommendResponse } from "./types";

export default function App() {
  const { wishlist, compare } = useStore();
  const [result, setResult] = useState<RecommendResponse | null>(null);
  const [browse, setBrowse] = useState<Product[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const [wishOpen, setWishOpen] = useState(false);
  const [compareOpen, setCompareOpen] = useState(false);
  const [lookbookOpen, setLookbookOpen] = useState(false);

  // Seed the page with a slice of the catalogue to browse before searching.
  useEffect(() => {
    api.catalog(12).then(setBrowse).catch(() => setError("Backend unreachable."));
  }, []);

  async function handleSearch(text: string, imageCaption?: string) {
    setLoading(true);
    setError(null);
    try {
      const res = await api.recommend({ text, image_caption: imageCaption, limit: 12 });
      setResult(res);
      window.scrollTo({ top: 0, behavior: "smooth" });
    } catch {
      setError("Something went wrong. Is the backend running on :8000?");
    } finally {
      setLoading(false);
    }
  }

  const shown = result?.results ?? browse;

  return (
    <div className="app">
      <header className="header">
        <div className="header__brand">
          <span className="header__logo">👗</span>
          <div>
            <h1>StyleAI</h1>
            <span className="header__tag">AI-powered fashion discovery</span>
          </div>
        </div>
        <nav className="header__nav">
          <button className="btn btn--ghost" onClick={() => setCompareOpen(true)}>
            Compare <span className="badge">{compare.length}</span>
          </button>
          <button className="btn btn--ghost" onClick={() => setWishOpen(true)}>
            Wishlist <span className="badge">{wishlist.length}</span>
          </button>
        </nav>
      </header>

      <main className="main">
        <section className="hero">
          <h2 className="hero__title">Describe it. We'll style it.</h2>
          <p className="hero__sub">
            Tell StyleAI your vibe or upload an outfit photo — Claude turns it
            into a style profile and matches it against 500 SKUs with semantic
            search.
          </p>
          <StyleInput onSubmit={handleSearch} loading={loading} />
          {error && <p className="error">{error}</p>}
        </section>

        {result && <ProfileBadge data={result} />}

        <section className="results">
          <div className="results__head">
            <h3>
              {result ? "Recommended for you" : "Browse the catalogue"}
            </h3>
            {result && (
              <button className="btn btn--ghost" onClick={() => setResult(null)}>
                Clear
              </button>
            )}
          </div>

          {loading ? (
            <div className="grid">
              {Array.from({ length: 8 }).map((_, i) => (
                <div className="card card--skeleton" key={i} />
              ))}
            </div>
          ) : (
            <div className="grid">
              {shown.map((p) => (
                <ProductCard key={p.id} product={p} />
              ))}
            </div>
          )}
        </section>
      </main>

      <WishlistDrawer
        open={wishOpen}
        onClose={() => setWishOpen(false)}
        onCreateLookbook={() => {
          setWishOpen(false);
          setLookbookOpen(true);
        }}
      />
      <ComparisonDrawer open={compareOpen} onClose={() => setCompareOpen(false)} />
      <LookbookModal open={lookbookOpen} onClose={() => setLookbookOpen(false)} />
    </div>
  );
}
