import { useEffect } from "react";

/** The browser's tab and a screen reader name the page by this. */
export function useTitle(title: string): void {
  useEffect(() => {
    document.title = `${title} - Software factory`;
  }, [title]);
}
