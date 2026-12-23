import { useQuery, useQueryClient } from "@tanstack/react-query";
import { useState } from "react";
import { HashRouter, Navigate, Route, Routes } from "react-router-dom";
import { ApiError, get, post } from "./api/client";
import type { Me } from "./api/types";
import { Layout } from "./components/Layout";
import { Problem } from "./components/Problem";
import { HistoryPage } from "./features/history/HistoryPage";
import { HomePage } from "./features/home/HomePage";
import { ResetPasswordPage } from "./features/signin/ResetPasswordPage";
import { SignInPage } from "./features/signin/SignInPage";
import { TeamPage } from "./features/team/TeamPage";

export function App() {
  const queries = useQueryClient();
  const [resetToken, setResetToken] = useState(
    () => window.location.hash.match(/^#reset=(.+)$/)?.[1],
  );
  const me = useQuery({
    queryKey: ["me"],
    queryFn: () => get<Me>("/api/me"),
    retry: false,
  });
  if (resetToken) {
    const leave = () => {
      window.history.replaceState(null, "", window.location.pathname);
      setResetToken(undefined);
      void queries.resetQueries();
    };
    return <ResetPasswordPage token={resetToken} onDone={leave} />;
  }
  if (me.isPending) {
    return <p className="p-6">Loading…</p>;
  }
  if (me.error instanceof ApiError && me.error.status === 401) {
    return <SignInPage onDone={() => queries.resetQueries()} />;
  }
  if (!me.data) {
    return <Problem error={me.error} />;
  }
  const signOut = async () => {
    await post("/api/sign-out");
    await queries.resetQueries();
  };
  return (
    <HashRouter>
      <Routes>
        <Route element={<Layout me={me.data} onSignOut={signOut} />}>
          <Route index element={<HomePage name={me.data.name} />} />
          {me.data.role === "ADMIN" && (
            <>
              <Route path="team" element={<TeamPage myEmail={me.data.email} />} />
              <Route path="history" element={<HistoryPage />} />
            </>
          )}
          <Route path="*" element={<Navigate to="/" replace />} />
        </Route>
      </Routes>
    </HashRouter>
  );
}
