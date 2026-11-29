import { type KeyboardEvent, type ReactNode, useId, useRef } from "react";

export interface Tab<Id extends string> {
  id: Id;
  label: string;
  content: ReactNode;
}

interface TabsProps<Id extends string> {
  label: string;
  tabs: readonly Tab<Id>[];
  activeId: Id;
  onChange: (id: Id) => void;
}

/** Shows one panel at a time. On wide screens, long panels scroll inside the card. */
export function Tabs<Id extends string>({ label, tabs, activeId, onChange }: TabsProps<Id>) {
  const baseId = useId();
  const buttons = useRef(new Map<Id, HTMLButtonElement>());

  function handleKeyDown(event: KeyboardEvent): void {
    const step = { ArrowRight: 1, ArrowLeft: -1 }[event.key];
    if (!step) return;
    const position = tabs.findIndex(({ id }) => id === activeId);
    const next = tabs[(position + step + tabs.length) % tabs.length];
    if (!next) return;
    event.preventDefault();
    onChange(next.id);
    buttons.current.get(next.id)?.focus();
  }

  return (
    <div className="flex min-w-0 flex-col rounded-lg border border-slate-200 bg-white md:min-h-0">
      <div
        role="tablist"
        aria-label={label}
        onKeyDown={handleKeyDown}
        className="flex shrink-0 border-b border-slate-200 px-1"
      >
        {tabs.map(({ id, label: tabLabel }) => (
          <button
            key={id}
            ref={(button) => {
              if (button) buttons.current.set(id, button);
              else buttons.current.delete(id);
            }}
            type="button"
            role="tab"
            id={`${baseId}-${id}-tab`}
            aria-controls={`${baseId}-${id}-panel`}
            aria-selected={id === activeId}
            tabIndex={id === activeId ? 0 : -1}
            onClick={() => { onChange(id); }}
            className="-mb-px max-w-28 flex-1 cursor-pointer border-b-2 border-transparent px-0.5 py-3 text-sm font-medium text-slate-600 hover:text-slate-900 aria-selected:border-teal-700 aria-selected:text-teal-800"
          >
            {tabLabel}
          </button>
        ))}
      </div>
      {tabs.map(({ id, label: tabLabel, content }) => (
        <div
          key={id}
          role="tabpanel"
          id={`${baseId}-${id}-panel`}
          aria-labelledby={`${baseId}-${id}-tab`}
          hidden={id !== activeId}
          tabIndex={0}
          className="p-4 sm:p-5 md:min-h-0 md:flex-1 md:overflow-y-auto"
        >
          <h2 className="sr-only">{tabLabel}</h2>
          {content}
        </div>
      ))}
    </div>
  );
}
