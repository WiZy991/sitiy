"use client";

import { FormEvent, useState } from "react";
import { useRouter } from "next/navigation";
import { Notice } from "@/components/Notice";
import { PhoneField } from "@/components/PhoneField";
import { Reveal } from "@/components/Reveal";
import { clientApi } from "@/lib/api";
import { messageFromUnknown } from "@/lib/errors";

export default function RegisterPage() {
  const router = useRouter();
  const [form, setForm] = useState({ first_name: "", phone: "", email: "", password: "" });
  const [error, setError] = useState("");

  async function submit(event: FormEvent) {
    event.preventDefault();
    setError("");
    if (!form.first_name.trim() || !form.phone.trim() || form.password.length < 8) {
      setError("Укажите имя, телефон и пароль не короче 8 символов.");
      return;
    }
    try {
      await clientApi("/auth/register/", { method: "POST", body: JSON.stringify(form) });
      router.push("/account");
    } catch (err) {
      setError(messageFromUnknown(err, "Не удалось создать аккаунт. Проверьте поля и попробуйте ещё раз."));
    }
  }

  return (
    <div className="shell py-16">
      <form onSubmit={submit} className="card mx-auto grid max-w-md gap-4 p-8">
        <h1 className="display text-3xl">Регистрация</h1>
        <label className="label">
          Имя
          <input className="field" required value={form.first_name} onChange={(e) => setForm({ ...form, first_name: e.target.value })} />
        </label>
        <label className="label">
          Телефон
          <PhoneField required value={form.phone} onChange={(phone) => setForm({ ...form, phone })} />
        </label>
        <label className="label">
          Email
          <input className="field" value={form.email} onChange={(e) => setForm({ ...form, email: e.target.value })} />
        </label>
        <label className="label">
          Пароль, не короче 8 символов
          <input className="field" required type="password" value={form.password} onChange={(e) => setForm({ ...form, password: e.target.value })} />
        </label>
        {error && <Notice tone="error" title="Регистрация не прошла">{error}</Notice>}
        <button className="btn">Зарегистрироваться</button>
      </form>
    </div>
  );
}
