import { post } from "../api/client";
import { useSend } from "../api/queries";

export default function SignOut() {
  const signOut = useSend((_: null) => post("/api/sign-out"));
  return (
    <button type="button" className="rounded-lg px-3 py-1.5 hover:bg-band-soft" onClick={() => signOut.mutate(null)}>
      Sign out
    </button>
  );
}
