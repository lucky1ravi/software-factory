import type { ReactNode } from "react";
import { SignInPage } from "./SignInPage";

interface Props {
  needed: boolean;
  onDone: () => void;
  children: ReactNode;
}

/**
 * When a sign-in ends in the middle of work, the person signs in over the page. The page
 * stays as it was underneath, with everything that was typed. It can't be seen or used
 * until then, because somebody else may be sitting there now.
 */
export function SignInAgain({ needed, onDone, children }: Props) {
  return (
    <>
      <div inert={needed} hidden={needed}>
        {children}
      </div>
      {needed && (
        <div className="min-h-screen bg-page px-4 py-1">
          <p role="status" className="mx-auto mt-8 max-w-sm">
            Your sign-in has ended. Sign in to go on where you were. What you typed is still there.
          </p>
          <SignInPage onDone={onDone} />
        </div>
      )}
    </>
  );
}
