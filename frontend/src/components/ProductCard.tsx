import { useStore } from "../context/StoreContext";
import type { Product, ScoredProduct } from "../types";

function isScored(p: Product | ScoredProduct): p is ScoredProduct {
  return typeof (p as ScoredProduct).score === "number";
}

export function ProductCard({ product }: { product: Product | ScoredProduct }) {
  const { isWished, isComparing, toggleWish, toggleCompare } = useStore();
  const wished = isWished(product.id);
  const comparing = isComparing(product.id);

  return (
    <article className="card">
      <div className="card__media">
        <img src={product.image} alt={product.name} loading="lazy" />
        {isScored(product) && (
          <span className="card__match" title="Semantic match score">
            {Math.round(product.score * 100)}% match
          </span>
        )}
        <button
          className={`card__wish ${wished ? "is-active" : ""}`}
          onClick={() => toggleWish(product)}
          aria-label={wished ? "Remove from wishlist" : "Add to wishlist"}
        >
          {wished ? "♥" : "♡"}
        </button>
      </div>
      <div className="card__body">
        <span className="card__brand">{product.brand}</span>
        <h3 className="card__name">{product.name}</h3>
        <div className="card__meta">
          <span className="tag">{product.style}</span>
          <span className="tag">{product.category}</span>
        </div>
        <div className="card__footer">
          <span className="card__price">${product.price.toFixed(2)}</span>
          <button
            className={`btn btn--ghost ${comparing ? "is-active" : ""}`}
            onClick={() => toggleCompare(product)}
          >
            {comparing ? "Comparing" : "Compare"}
          </button>
        </div>
      </div>
    </article>
  );
}
