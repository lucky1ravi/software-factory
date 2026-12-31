import { useMutation } from "@tanstack/react-query";
import type { ReactNode } from "react";
import { ApiError } from "../../api/client";
import { Door } from "../../components/Door";
import { Problem } from "../../components/Problem";
import { Waiting } from "../../kit/parts";
import { SignInPage } from "./SignInPage";

interface Front {
  /** Asks the server who it is now. With its answer, this isn't needed any more. */
  ask: () => Promise<unknown>;
  onCodes: (shown: boolean) => void;
}

interface Props extends Front {
  needed: boolean;
  children: ReactNode;
}

/**
 * When a sign-in ends in the middle of work, the person signs in over the page. The page
 * stays as it was underneath, with everything that was typed. It can't be seen or used
 * until then, because somebody else may be sitting there now.
 */
export function SignInAgain({ needed, children, ...front }: Props) {
  return (
    <>
      <div inert={needed} hidden={needed}>
        {children}
      </div>
      {needed && <InFront {...front} />}
    </>
  );
}

/** Stays until the server has said who it is. So a lost answer after the right code costs nothing. */
function InFront({ ask, onCodes }: Front) {
  const { mutate, isIdle, error } = useMutation({ mutationFn: ask });
  const unknown = error instanceof ApiError && error.status === 401;
  if (isIdle || unknown) {
    return <SignInPage onDone={() => mutate()} onCodes={onCodes} ended />;
  }
  return (
    <Door title="You are signed in">
      {error ? <Problem error={error} onRetry={() => mutate()} /> : <Waiting />}
    </Door>
  );
}
