import { useQuery, useQueryClient } from "@tanstack/react-query";
import { useEffect, useState } from "react";
import { HashRouter, Navigate, Route, Routes } from "react-router-dom";
import { ApiError, get, onSignedOut, post } from "./api/client";
import type { Me } from "./api/types";
import { Door } from "./components/Door";
import { Layout } from "./components/Layout";
import { Problem } from "./components/Problem";
import { HistoryPage } from "./features/history/HistoryPage";
import { HomePage } from "./features/home/HomePage";
import { NotificationsPage } from "./features/notifications/NotificationsPage";
import { ProfilePage } from "./features/profile/ProfilePage";
import { ResetPasswordPage } from "./features/signin/ResetPasswordPage";
import { SignInAgain } from "./features/signin/SignInAgain";
import { SignInPage } from "./features/signin/SignInPage";
import { Kit } from "./kit/Kit";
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
  const [ended, setEnded] = useState(false);
  useEffect(() => onSignedOut(() => setEnded(true)), []);
  if (resetToken) {
    const leave = () => {
      window.history.replaceState(null, "", window.location.pathname);
      setResetToken(undefined);
      void queries.resetQueries();
    };
    return <ResetPasswordPage token={resetToken} onDone={leave} />;
  }
  if (me.isPending) {
    return (
      <p role="status" className="p-6">
        Loading…
      </p>
    );
  }
  const startAfresh = async () => {
    setEnded(false);
    await queries.resetQueries();
  };
  if (!me.data && me.error instanceof ApiError && me.error.status === 401) {
    return <SignInPage onDone={startAfresh} />;
  }
  if (!me.data) {
    return (
      <Door title="The app can't start right now">
        <Problem error={me.error} onRetry={() => void me.refetch()} />
      </Door>
    );
  }
  const signOut = async () => {
    await post("/api/sign-out");
    await startAfresh();
  };
  const goOn = async () => {
    const now = await get<Me>("/api/me").catch(() => null);
    // Somebody else, or another role: nothing of the page before may stay.
    if (now?.email !== me.data.email || now.role !== me.data.role) {
      await startAfresh();
      return;
    }
    queries.setQueryData(["me"], now);
    setEnded(false);
    await queries.invalidateQueries();
  };
  return (
    // The key throws the page away, with all that was typed, when somebody else signs in.
    <SignInAgain key={`${me.data.email} ${me.data.role}`} needed={ended} onDone={goOn}>
      <Kit>
        <HashRouter>
          <Routes>
            <Route element={<Layout me={me.data} onSignOut={signOut} />}>
              <Route index element={<HomePage me={me.data} />} />
              <Route path="profile" element={<ProfilePage me={me.data} />} />
              <Route path="notifications" element={<NotificationsPage />} />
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
      </Kit>
    </SignInAgain>
  );
}
