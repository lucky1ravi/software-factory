import { post } from "../api/client";
import { useSend } from "../api/queries";
import { IconButton } from "./Button";

/** `small` stands alone in a narrow menu, so its name comes beside it. */
export default function SignOut({ small }: { small: boolean }) {
  const signOut = useSend((_: null) => post("/api/sign-out"));
  return <IconButton icon="leave" label="Sign out" beside={small} onClick={() => signOut.mutate(null)} />;
}
