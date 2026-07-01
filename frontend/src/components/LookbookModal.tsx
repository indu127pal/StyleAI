import { useState } from "react";
import { api } from "../api/client";
import { useStore } from "../context/StoreContext";
import type { Lookbook } from "../types";

interface Props {
  open: boolean;
  onClose: () => void;
}

export function LookbookModal({ open, onClose }: Props) {
  const { wishlist } = useStore();
  const [title, setTitle] = useState("My StyleAI Lookbook");
  const [note, setNote] = useState("");
  const [lookbook, setLookbook] = useState<Lookbook | null>(null);
  const [loading, setLoading] = useState(false);
  const [copied, setCopied] = useState(false);

  if (!open) return null;

  async function generate() {
    setLoading(true);
    try {
      const lb = await api.createLookbook(
        title,
        wishlist.map((p) => p.id),
        note || undefined,
      );
      setLookbook(lb);
    } finally {
      setLoading(false);
    }
  }

  function copyShareLink() {
    if (!lookbook) return;
    const url = `${window.location.origin}${lookbook.share_url}`;
    navigator.clipboard?.writeText(url);
    setCopied(true);
    setTimeout(() => setCopied(false), 1500);
  }

  return (
    <div className="modal-backdrop" onClick={onClose}>
      <div className="modal" onClick={(e) => e.stopPropagation()}>
        <button className="drawer__close modal__close" onClick={onClose}>
          ✕
        </button>

        {!lookbook ? (
          <>
            <h2>Create a lookbook</h2>
            <p className="modal__sub">
              Bundle your {wishlist.length} saved item
              {wishlist.length === 1 ? "" : "s"} into a shareable edit.
            </p>
            <label className="field">
              <span>Title</span>
              <input value={title} onChange={(e) => setTitle(e.target.value)} />
            </label>
            <label className="field">
              <span>Note (optional)</span>
              <textarea
                value={note}
                onChange={(e) => setNote(e.target.value)}
                rows={2}
              />
            </label>
            <button
              className="btn btn--primary"
              onClick={generate}
              disabled={loading || wishlist.length === 0}
            >
              {loading ? "Generating…" : "Generate lookbook"}
            </button>
          </>
        ) : (
          <>
            <h2>{lookbook.title}</h2>
            <p className="modal__caption">{lookbook.caption}</p>
            <div className="lookbook__grid">
              {lookbook.products.map((p) => (
                <img key={p.id} src={p.image} alt={p.name} />
              ))}
            </div>
            <div className="lookbook__total">
              Total: ${lookbook.total_price.toFixed(2)}
            </div>
            <div className="lookbook__share">
              <input
                readOnly
                value={`${window.location.origin}${lookbook.share_url}`}
              />
              <button className="btn btn--primary" onClick={copyShareLink}>
                {copied ? "Copied!" : "Copy link"}
              </button>
            </div>
          </>
        )}
      </div>
    </div>
  );
}
