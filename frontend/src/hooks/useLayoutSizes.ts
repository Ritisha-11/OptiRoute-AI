import { useState } from "react";

const STORAGE_KEY = "optiroute-layout";

/** Block sizes, as percentages of the space they share. */
export interface LayoutSizes {
  left: number;
  top: number;
}

export const DEFAULT_SIZES: LayoutSizes = { left: 32, top: 45 };
export const MIN_SIZE = 25;
export const MAX_SIZE = 75;

export function clampSize(value: number): number {
  return Math.min(MAX_SIZE, Math.max(MIN_SIZE, value));
}

function readSize(saved: object, key: keyof LayoutSizes): number {
  const value: unknown = Reflect.get(saved, key);
  return typeof value === "number" ? clampSize(value) : DEFAULT_SIZES[key];
}

function loadSizes(): LayoutSizes {
  try {
    const saved: unknown = JSON.parse(localStorage.getItem(STORAGE_KEY) ?? "null");
    if (typeof saved !== "object" || saved === null) return DEFAULT_SIZES;
    return { left: readSize(saved, "left"), top: readSize(saved, "top") };
  } catch {
    return DEFAULT_SIZES;
  }
}

/** Keeps the block sizes in this browser. Resizing still works if storage is blocked. */
export function useLayoutSizes() {
  const [sizes, setSizes] = useState(loadSizes);

  function update(next: LayoutSizes): void {
    setSizes(next);
    try {
      localStorage.setItem(STORAGE_KEY, JSON.stringify(next));
    } catch {
      // The sizes last until the page reloads.
    }
  }

  return { sizes, update };
}
