import { NavLink, Outlet } from "react-router-dom";
import type { Me } from "../api/types";
import { ErrorBoundary } from "./ErrorBoundary";

interface Props {
  me: Me;
  onSignOut: () => void;
}

export function Layout({ me, onSignOut }: Props) {
  const link = ({ isActive }: { isActive: boolean }) =>
    isActive ? "font-semibold text-brand underline underline-offset-8" : "text-soft";
  return (
    <>
      <header className="border-b border-line bg-white">
        <nav className="mx-auto flex max-w-4xl flex-wrap items-center gap-6 px-4 py-3">
          <NavLink to="/" end className={link}>
            Home
          </NavLink>
          {me.role === "ADMIN" && (
            <>
              <NavLink to="/team" className={link}>
                Team
              </NavLink>
              <NavLink to="/history" className={link}>
                History
              </NavLink>
            </>
          )}
          {/* A long address breaks, so that a phone screen doesn't scroll sideways. */}
          <span className="ml-auto min-w-0 wrap-anywhere text-soft">{me.email}</span>
          <button type="button" onClick={onSignOut} className="underline">
            Sign out
          </button>
        </nav>
      </header>
      <main className="mx-auto max-w-4xl px-4 py-8">
        <ErrorBoundary>
          <Outlet />
        </ErrorBoundary>
      </main>
    </>
  );
}
