"use client";

import { useState } from "react";

export type FaqItem = { id: number; question: string; answer: string; group: string };

export function FaqList({ items }: { items: FaqItem[] }) {
  const [open, setOpen] = useState<number | null>(items[0]?.id ?? null);
  if (!items.length) return null;
  const groups = [...new Set(items.map((item) => item.group))];

  return (
    <div className="grid gap-6">
      {groups.map((group) => (
        <div key={group}>
          <h3 className="mb-3 text-lg font-semibold">{group}</h3>
          <div className="grid gap-2">
            {items
              .filter((item) => item.group === group)
              .map((item) => {
                const expanded = open === item.id;
                return (
                  <div key={item.id} className="card">
                    <button
                      type="button"
                      className="flex w-full items-center justify-between gap-4 px-5 py-4 text-left font-semibold"
                      aria-expanded={expanded}
                      onClick={() => setOpen(expanded ? null : item.id)}
                    >
                      {item.question}
                      <span aria-hidden>{expanded ? "−" : "+"}</span>
                    </button>
                    {expanded && <p className="px-5 pb-4 text-[var(--muted)]">{item.answer}</p>}
                  </div>
                );
              })}
          </div>
        </div>
      ))}
    </div>
  );
}
