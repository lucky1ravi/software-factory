import { useQuery, useQueryClient } from "@tanstack/react-query";
import { useEffect, useLayoutEffect, useState } from "react";
import { HashRouter, Navigate, Route, Routes } from "react-router-dom";
import { get, onSignedOut, post } from "./api/client";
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
import { Waiting } from "./kit/parts";
import { TeamPage } from "./features/team/TeamPage";

/** Another name for the same person changes nothing. Another person, or another role, changes everything. */
const who = (me: Me) => `${me.email} ${me.role}`;
const LOADED = { predicate: ({ queryKey }: { queryKey: readonly unknown[] }) => queryKey[0] !== "me" };

export function App() {
  const queries = useQueryClient();
  const [resetToken, setResetToken] = useState(
    () => window.location.hash.match(/^#reset=(.+)$/)?.[1],
  );
  /** The server doesn't know who this is, so the sign-in page is open. */
  const [signedOut, setSignedOut] = useState(false);
  /** The recovery codes come only once, so nothing may take them away before they are saved. */
  const [showsCodes, setShowsCodes] = useState(false);
  const me = useQuery({
    queryKey: ["me"],
    queryFn: async () => {
      const now = await get<Me>("/api/me");
      const before = queries.getQueryData<Me>(["me"]);
      // Somebody else signed in, perhaps in another tab: nothing that was loaded before may stay.
      if (before && who(before) !== who(now)) {
        queries.removeQueries(LOADED);
      }
      return now;
    },
    refetchOnWindowFocus: !showsCodes,
    refetchOnReconnect: !showsCodes,
  });
  useEffect(() => onSignedOut(() => setSignedOut(true)), []);
  // Signed in, here or in another tab: the page goes on where it was.
  useLayoutEffect(() => {
    if (signedOut) {
      setSignedOut(false);
      void queries.invalidateQueries(LOADED);
    }
  }, [me.dataUpdatedAt]);
  if (resetToken) {
    const leave = () => {
      window.history.replaceState(null, "", window.location.pathname);
      setResetToken(undefined);
      void queries.resetQueries();
    };
    return <ResetPasswordPage token={resetToken} onDone={leave} />;
  }
  const startAfresh = async () => {
    setSignedOut(false);
    await queries.resetQueries();
  };
  // Before "Loading…": whoever comes back from the app with the codes finds this page as it was.
  if (signedOut && !me.data) {
    return <SignInPage onDone={() => void startAfresh()} onCodes={setShowsCodes} />;
  }
  if (me.isPending) {
    return (
      <div className="p-6">
        <Waiting />
      </div>
    );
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
  return (
    <SignInAgain needed={signedOut} ask={() => me.refetch({ throwOnError: true })} onCodes={setShowsCodes}>
      {/* The key throws the page away, with all that was typed, when somebody else signs in. */}
      <Kit key={who(me.data)}>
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
