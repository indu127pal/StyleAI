import { useStore } from "../context/StoreContext";

interface Props {
  open: boolean;
  onClose: () => void;
  onCreateLookbook: () => void;
}

export function WishlistDrawer({ open, onClose, onCreateLookbook }: Props) {
  const { wishlist, removeWish } = useStore();

  return (
    <aside className={`drawer ${open ? "is-open" : ""}`} aria-hidden={!open}>
      <div className="drawer__head">
        <h2>Wishlist ({wishlist.length})</h2>
        <button className="drawer__close" onClick={onClose} aria-label="Close">
          ✕
        </button>
      </div>

      {wishlist.length === 0 ? (
        <p className="drawer__empty">
          Tap the ♡ on any product to save it here.
        </p>
      ) : (
        <ul className="drawer__list">
          {wishlist.map((p) => (
            <li className="drawer__item" key={p.id}>
              <img src={p.image} alt={p.name} />
              <div className="drawer__item-body">
                <strong>{p.name}</strong>
                <span>{p.brand}</span>
                <span className="drawer__price">${p.price.toFixed(2)}</span>
              </div>
              <button
                className="drawer__remove"
                onClick={() => removeWish(p.id)}
                aria-label="Remove"
              >
                ✕
              </button>
            </li>
          ))}
        </ul>
      )}

      {wishlist.length > 0 && (
        <button className="btn btn--primary drawer__cta" onClick={onCreateLookbook}>
          Create shareable lookbook
        </button>
      )}
    </aside>
  );
}
