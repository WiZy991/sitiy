"use client";

import { formatPhone } from "@/lib/phone";

export function PhoneField({
  value,
  onChange,
  required,
  autoComplete = "tel",
  placeholder = "+7 (___) ___-__-__",
}: {
  value: string;
  onChange: (value: string) => void;
  required?: boolean;
  autoComplete?: string;
  placeholder?: string;
}) {
  return (
    <input
      className="field"
      type="tel"
      inputMode="tel"
      autoComplete={autoComplete}
      placeholder={placeholder}
      required={required}
      value={formatPhone(value)}
      onChange={(event) => onChange(formatPhone(event.target.value))}
    />
  );
}
