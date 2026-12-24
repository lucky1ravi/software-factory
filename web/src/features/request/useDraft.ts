import { useEffect, useState } from "react";

/**
 * A form that is still there after a look at another page. It is kept in this
 * browser tab only, and only text: files have to be chosen again.
 */
export function useDraft<T extends object>(key: string, empty: T) {
  const [form, setForm] = useState<T>(() => {
    try {
      return { ...empty, ...(JSON.parse(sessionStorage.getItem(key) ?? "{}") as Partial<T>) };
    } catch {
      return empty;
    }
  });
  useEffect(() => {
    try {
      sessionStorage.setItem(key, JSON.stringify(form));
    } catch {
      // A browser that keeps nothing still shows the form.
    }
  }, [key, form]);
  return [form, setForm] as const;
}
