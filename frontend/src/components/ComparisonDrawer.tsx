import { useStore } from "../context/StoreContext";
import type { Product } from "../types";

const ATTRIBUTES: { label: string; get: (p: Product) => string }[] = [
  { label: "Brand", get: (p) => p.brand },
  { label: "Price", get: (p) => `$${p.price.toFixed(2)}` },
  { label: "Category", get: (p) => p.category },
  { label: "Style", get: (p) => p.style },
  { label: "Color", get: (p) => p.color },
  { label: "Season", get: (p) => p.season },
];

interface Props {
  open: boolean;
  onClose: () => void;
}

export function ComparisonDrawer({ open, onClose }: Props) {
  const { compare, removeCompare, clearCompare } = useStore();

  return (
    <div className={`compare ${open ? "is-open" : ""}`} aria-hidden={!open}>
      <div className="compare__head">
        <h2>Compare ({compare.length})</h2>
        <div className="compare__actions">
          {compare.length > 0 && (
            <button className="btn btn--ghost" onClick={clearCompare}>
              Clear all
            </button>
          )}
          <button className="drawer__close" onClick={onClose} aria-label="Close">
            ✕
          </button>
        </div>
      </div>

      {compare.length === 0 ? (
        <p className="drawer__empty">
          Add up to 4 products via “Compare” to see them side by side.
        </p>
      ) : (
        <div className="compare__scroll">
          <table className="compare__table">
            <thead>
              <tr>
                <th />
                {compare.map((p) => (
                  <th key={p.id}>
                    <img src={p.image} alt={p.name} />
                    <div className="compare__name">{p.name}</div>
                    <button
                      className="drawer__remove"
                      onClick={() => removeCompare(p.id)}
                      aria-label="Remove"
                    >
                      ✕
                    </button>
                  </th>
                ))}
              </tr>
            </thead>
            <tbody>
              {ATTRIBUTES.map((attr) => (
                <tr key={attr.label}>
                  <td className="compare__label">{attr.label}</td>
                  {compare.map((p) => (
                    <td key={p.id}>{attr.get(p)}</td>
                  ))}
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
}
