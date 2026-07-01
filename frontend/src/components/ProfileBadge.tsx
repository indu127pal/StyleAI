import type { RecommendResponse } from "../types";

/** Shows the structured style attributes Claude (or the fallback) extracted. */
export function ProfileBadge({ data }: { data: RecommendResponse }) {
  const { profile, source } = data;
  const chips = [
    ...profile.aesthetics,
    ...profile.colors,
    ...profile.garments,
    ...(profile.occasion ? [profile.occasion] : []),
  ];

  return (
    <div className="profile">
      <div className="profile__head">
        <span className="profile__title">Your style profile</span>
        <span className={`profile__source profile__source--${source}`}>
          {source === "anthropic" ? "✦ Claude" : "heuristic"}
        </span>
      </div>
      {profile.search_query && (
        <p className="profile__query">
          Semantic query: <em>{profile.search_query}</em>
        </p>
      )}
      <div className="profile__chips">
        {chips.length > 0 ? (
          chips.map((c) => (
            <span className="chip chip--static" key={c}>
              {c}
            </span>
          ))
        ) : (
          <span className="profile__muted">No attributes extracted.</span>
        )}
      </div>
    </div>
  );
}
