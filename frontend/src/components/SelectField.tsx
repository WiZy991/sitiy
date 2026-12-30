"use client";

import { useEffect, useId, useMemo, useRef, useState, type KeyboardEvent as ReactKeyboardEvent } from "react";

export type SelectOption = {
  value: string;
  label: string;
  disabled?: boolean;
};

export function SelectField({
  name,
  value,
  defaultValue = "",
  onChange,
  options,
  disabled = false,
  placeholder = "Выберите",
  required = false,
}: {
  name?: string;
  value?: string;
  defaultValue?: string;
  onChange?: (value: string) => void;
  options: SelectOption[];
  disabled?: boolean;
  placeholder?: string;
  required?: boolean;
}) {
  const listId = useId();
  const rootRef = useRef<HTMLDivElement>(null);
  const triggerRef = useRef<HTMLButtonElement>(null);
  const menuRef = useRef<HTMLDivElement>(null);
  const [open, setOpen] = useState(false);
  const [internal, setInternal] = useState(defaultValue);
  const [activeIndex, setActiveIndex] = useState(0);
  const [openUp, setOpenUp] = useState(false);
  const [maxHeight, setMaxHeight] = useState(280);
  const current = value !== undefined ? value : internal;

  const selected = useMemo(
    () => options.find((option) => option.value === current),
    [options, current],
  );

  useEffect(() => {
    if (value === undefined) setInternal(defaultValue);
  }, [defaultValue, value]);

  useEffect(() => {
    if (!open) return;
    const selectedIndex = Math.max(0, options.findIndex((option) => option.value === current && !option.disabled));
    setActiveIndex(selectedIndex);
  }, [open, options, current]);

  useEffect(() => {
    if (!open) return;

    const place = () => {
      const trigger = triggerRef.current;
      if (!trigger) return;
      const rect = trigger.getBoundingClientRect();
      const gap = 6;
      const spaceBelow = window.innerHeight - rect.bottom - gap - 12;
      const spaceAbove = rect.top - gap - 12;
      const nextOpenUp = spaceBelow < 180 && spaceAbove > spaceBelow;
      setOpenUp(nextOpenUp);
      setMaxHeight(Math.max(140, Math.min(280, nextOpenUp ? spaceAbove : spaceBelow)));
    };

    const onPointer = (event: MouseEvent) => {
      const target = event.target as Node | null;
      if (rootRef.current?.contains(target)) return;
      setOpen(false);
    };

    const onKey = (event: KeyboardEvent) => {
      if (event.key === "Escape") {
        event.preventDefault();
        setOpen(false);
        triggerRef.current?.focus();
      }
    };

    place();
    window.addEventListener("resize", place);
    window.addEventListener("scroll", place, true);
    window.addEventListener("mousedown", onPointer);
    window.addEventListener("keydown", onKey);
    return () => {
      window.removeEventListener("resize", place);
      window.removeEventListener("scroll", place, true);
      window.removeEventListener("mousedown", onPointer);
      window.removeEventListener("keydown", onKey);
    };
  }, [open]);

  useEffect(() => {
    if (!open) return;
    const menu = menuRef.current;
    const item = menu?.querySelector<HTMLElement>(`[data-index="${activeIndex}"]`);
    if (!menu || !item) return;
    const top = item.offsetTop;
    const bottom = top + item.offsetHeight;
    if (top < menu.scrollTop) menu.scrollTop = top;
    else if (bottom > menu.scrollTop + menu.clientHeight) menu.scrollTop = bottom - menu.clientHeight;
  }, [activeIndex, open]);

  function commit(next: string) {
    if (value === undefined) setInternal(next);
    onChange?.(next);
    setOpen(false);
    triggerRef.current?.focus();
  }

  function move(step: number) {
    if (!options.length) return;
    let index = activeIndex;
    for (let i = 0; i < options.length; i += 1) {
      index = (index + step + options.length) % options.length;
      if (!options[index]?.disabled) {
        setActiveIndex(index);
        return;
      }
    }
  }

  function onTriggerKey(event: ReactKeyboardEvent<HTMLButtonElement>) {
    if (disabled) return;
    if (event.key === "ArrowDown" || event.key === "ArrowUp" || event.key === "Enter" || event.key === " ") {
      event.preventDefault();
      if (!open) {
        setOpen(true);
        return;
      }
      if (event.key === "ArrowDown") move(1);
      if (event.key === "ArrowUp") move(-1);
      if (event.key === "Enter" || event.key === " ") {
        const option = options[activeIndex];
        if (option && !option.disabled) commit(option.value);
      }
    }
    if (event.key === "Home" && open) {
      event.preventDefault();
      const first = options.findIndex((option) => !option.disabled);
      if (first >= 0) setActiveIndex(first);
    }
    if (event.key === "End" && open) {
      event.preventDefault();
      const last = [...options].reverse().findIndex((option) => !option.disabled);
      if (last >= 0) setActiveIndex(options.length - 1 - last);
    }
  }

  return (
    <div className={`select-field ${open ? "is-open" : ""}`} ref={rootRef}>
      {name && <input type="hidden" name={name} value={current} required={required} />}
      <button
        ref={triggerRef}
        type="button"
        className="field select-trigger"
        disabled={disabled}
        aria-haspopup="listbox"
        aria-expanded={open}
        aria-controls={listId}
        onClick={() => setOpen((value) => !value)}
        onKeyDown={onTriggerKey}
      >
        <span>{selected?.label || placeholder}</span>
        <span className={`select-chevron ${open ? "is-open" : ""}`} aria-hidden="true" />
      </button>
      {open && (
        <div
          ref={menuRef}
          id={listId}
          className={`select-menu ${openUp ? "is-up" : ""}`}
          role="listbox"
          style={{ maxHeight }}
        >
          {options.length === 0 && <div className="select-empty">Нет вариантов</div>}
          {options.map((option, index) => (
            <button
              key={`${option.value}-${index}`}
              type="button"
              role="option"
              data-index={index}
              className={`select-option ${option.value === current ? "is-selected" : ""} ${index === activeIndex ? "is-active" : ""}`}
              aria-selected={option.value === current}
              disabled={option.disabled}
              onMouseEnter={() => setActiveIndex(index)}
              onClick={() => {
                if (!option.disabled) commit(option.value);
              }}
            >
              {option.label}
            </button>
          ))}
        </div>
      )}
    </div>
  );
}
