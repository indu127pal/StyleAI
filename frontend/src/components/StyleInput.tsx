import { useState } from "react";

const EXAMPLES = [
  "cozy neutral knitwear for the office",
  "y2k streetwear in cobalt and black",
  "old money linen for a summer wedding",
  "edgy leather jacket, grunge vibe",
];

interface Props {
  onSubmit: (text: string, imageCaption?: string) => void;
  loading: boolean;
}

export function StyleInput({ onSubmit, loading }: Props) {
  const [text, setText] = useState("");
  const [imageName, setImageName] = useState<string | null>(null);
  const [imageCaption, setImageCaption] = useState<string>("");

  function handleImage(e: React.ChangeEvent<HTMLInputElement>) {
    const file = e.target.files?.[0];
    if (!file) return;
    // We don't ship the raw image to the model in this demo — we derive a
    // caption from the filename as a lightweight stand-in for vision input.
    setImageName(file.name);
    const caption = file.name
      .replace(/\.[a-z0-9]+$/i, "")
      .replace(/[_-]+/g, " ");
    setImageCaption(`outfit photo described as: ${caption}`);
  }

  function submit(e: React.FormEvent) {
    e.preventDefault();
    if (!text.trim() && !imageCaption) return;
    onSubmit(text.trim(), imageCaption || undefined);
  }

  return (
    <form className="styleinput" onSubmit={submit}>
      <textarea
        className="styleinput__text"
        placeholder="Describe your style or the occasion…"
        value={text}
        onChange={(e) => setText(e.target.value)}
        rows={3}
      />

      <div className="styleinput__row">
        <label className="btn btn--ghost styleinput__upload">
          {imageName ? `📷 ${imageName}` : "📷 Upload outfit photo"}
          <input type="file" accept="image/*" onChange={handleImage} hidden />
        </label>
        <button className="btn btn--primary" type="submit" disabled={loading}>
          {loading ? "Styling…" : "Get recommendations"}
        </button>
      </div>

      <div className="styleinput__examples">
        {EXAMPLES.map((ex) => (
          <button
            type="button"
            key={ex}
            className="chip"
            onClick={() => setText(ex)}
          >
            {ex}
          </button>
        ))}
      </div>
    </form>
  );
}
