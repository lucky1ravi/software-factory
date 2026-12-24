import { post } from "../api/client";
import { useSend } from "../api/queries";

export default function SignOut() {
  const signOut = useSend((_: null) => post("/api/sign-out"));
  return (
    <button type="button" className="min-h-10 rounded-md px-3 font-medium text-mute hover:bg-soft" onClick={() => signOut.mutate(null)}>
      Sign out
    </button>
  );
}
