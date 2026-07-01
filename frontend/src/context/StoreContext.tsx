import { createContext, useCallback, useContext, useMemo } from "react";
import type { ReactNode } from "react";
import { useLocalStorage } from "../hooks/useLocalStorage";
import type { Product } from "../types";

const MAX_COMPARE = 4;

interface StoreContextValue {
  wishlist: Product[];
  compare: Product[];
  isWished: (id: string) => boolean;
  isComparing: (id: string) => boolean;
  toggleWish: (product: Product) => void;
  toggleCompare: (product: Product) => void;
  removeWish: (id: string) => void;
  removeCompare: (id: string) => void;
  clearCompare: () => void;
}

const StoreContext = createContext<StoreContextValue | null>(null);

export function StoreProvider({ children }: { children: ReactNode }) {
  const [wishlist, setWishlist] = useLocalStorage<Product[]>("styleai:wishlist", []);
  const [compare, setCompare] = useLocalStorage<Product[]>("styleai:compare", []);

  const isWished = useCallback(
    (id: string) => wishlist.some((p) => p.id === id),
    [wishlist],
  );
  const isComparing = useCallback(
    (id: string) => compare.some((p) => p.id === id),
    [compare],
  );

  const toggleWish = useCallback(
    (product: Product) =>
      setWishlist((prev) =>
        prev.some((p) => p.id === product.id)
          ? prev.filter((p) => p.id !== product.id)
          : [...prev, product],
      ),
    [setWishlist],
  );

  const toggleCompare = useCallback(
    (product: Product) =>
      setCompare((prev) => {
        if (prev.some((p) => p.id === product.id)) {
          return prev.filter((p) => p.id !== product.id);
        }
        if (prev.length >= MAX_COMPARE) return prev; // cap the comparison drawer
        return [...prev, product];
      }),
    [setCompare],
  );

  const removeWish = useCallback(
    (id: string) => setWishlist((prev) => prev.filter((p) => p.id !== id)),
    [setWishlist],
  );
  const removeCompare = useCallback(
    (id: string) => setCompare((prev) => prev.filter((p) => p.id !== id)),
    [setCompare],
  );
  const clearCompare = useCallback(() => setCompare([]), [setCompare]);

  const value = useMemo(
    () => ({
      wishlist,
      compare,
      isWished,
      isComparing,
      toggleWish,
      toggleCompare,
      removeWish,
      removeCompare,
      clearCompare,
    }),
    [wishlist, compare, isWished, isComparing, toggleWish, toggleCompare, removeWish, removeCompare, clearCompare],
  );

  return <StoreContext.Provider value={value}>{children}</StoreContext.Provider>;
}

export function useStore(): StoreContextValue {
  const ctx = useContext(StoreContext);
  if (!ctx) throw new Error("useStore must be used within a StoreProvider");
  return ctx;
}

export { MAX_COMPARE };
