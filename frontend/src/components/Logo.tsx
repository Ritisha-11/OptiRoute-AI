/** Shows one question being routed to two possible models. */
export function Logo() {
  return (
    <svg
      aria-hidden="true"
      viewBox="0 0 32 32"
      className="size-8 shrink-0 rounded-lg bg-accent/15 text-accent"
      fill="none"
      stroke="currentColor"
      strokeWidth="2"
      strokeLinecap="round"
    >
      <path d="M8 16h5c4 0 4-6 8-6M13 16c4 0 4 6 8 6" />
      <circle cx="8" cy="16" r="2" fill="currentColor" />
      <circle cx="23" cy="10" r="2" />
      <circle cx="23" cy="22" r="2" />
    </svg>
  );
}
