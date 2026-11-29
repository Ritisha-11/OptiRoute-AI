import type { KeyboardEvent, PointerEvent } from "react";

import { clampSize, MAX_SIZE, MIN_SIZE } from "../hooks/useLayoutSizes";

const KEYBOARD_STEP = 2;

interface DividerProps {
  /** A vertical divider changes widths. A horizontal divider changes heights. */
  orientation: "vertical" | "horizontal";
  label: string;
  size: number;
  onResize: (size: number) => void;
  onReset: () => void;
}

/** Resizes the block before it, as a percentage of its parent. Hidden on small screens. */
export function Divider({ orientation, label, size, onResize, onReset }: DividerProps) {
  const isVertical = orientation === "vertical";

  function handlePointerMove(event: PointerEvent<HTMLDivElement>): void {
    const divider = event.currentTarget;
    const area = divider.parentElement?.getBoundingClientRect();
    if (!area || !divider.hasPointerCapture(event.pointerId)) return;
    const position = isVertical
      ? (event.clientX - area.left - divider.offsetWidth / 2) / area.width
      : (event.clientY - area.top - divider.offsetHeight / 2) / area.height;
    onResize(clampSize(position * 100));
  }

  function handleKeyDown(event: KeyboardEvent): void {
    const next = {
      [isVertical ? "ArrowLeft" : "ArrowUp"]: size - KEYBOARD_STEP,
      [isVertical ? "ArrowRight" : "ArrowDown"]: size + KEYBOARD_STEP,
      Home: MIN_SIZE,
      End: MAX_SIZE,
    }[event.key];
    if (next === undefined) return;
    event.preventDefault();
    onResize(clampSize(next));
  }

  return (
    <div
      role="separator"
      aria-label={label}
      aria-orientation={orientation}
      aria-valuenow={Math.round(size)}
      aria-valuemin={MIN_SIZE}
      aria-valuemax={MAX_SIZE}
      tabIndex={0}
      title="Drag to resize. Double-click to reset."
      onPointerDown={(event) => { event.currentTarget.setPointerCapture(event.pointerId); }}
      onPointerMove={handlePointerMove}
      onKeyDown={handleKeyDown}
      onDoubleClick={onReset}
      className={`group hidden touch-none items-center justify-center rounded select-none focus-visible:outline-2 focus-visible:outline-teal-700 md:flex ${isVertical ? "cursor-col-resize" : "cursor-row-resize"}`}
    >
      <span
        aria-hidden="true"
        className={`rounded-full bg-slate-300 group-hover:bg-teal-700 group-active:bg-teal-700 ${isVertical ? "h-12 w-1" : "h-1 w-12"}`}
      />
    </div>
  );
}
