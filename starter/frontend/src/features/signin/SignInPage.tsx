import { useQuery } from "@tanstack/react-query";
import { useState } from "react";
import { get } from "../../api/client";
import type { NextStep, SignedIn, SignInOptions } from "../../api/types";
import { CodeSetup } from "./CodeSetup";
import { CodeStep } from "./CodeStep";
import { ForgotStep } from "./ForgotStep";
import { NewPasswordStep } from "./NewPasswordStep";
import { PasswordStep } from "./PasswordStep";
import { RecoveryCodes } from "./RecoveryCodes";
import { RecoveryStep } from "./RecoveryStep";

type Step = NextStep | "PASSWORD" | "RECOVERY" | "FORGOT";

export function SignInPage({ onDone }: { onDone: () => void }) {
  const options = useQuery({
    queryKey: ["sign-in-options"],
    queryFn: () => get<SignInOptions>("/api/sign-in/options"),
    retry: false,
    staleTime: Infinity,
    gcTime: 0,
  });
  const [chosen, setStep] = useState<Step | null>(null);
  // Back from the company's login, the next step is already waiting.
  const step: Step = chosen ?? options.data?.next ?? "PASSWORD";
  const companyRefused = window.location.hash === "#signin-failed";
  const [codes, setCodes] = useState<string[]>([]);
  const signedIn = (answer: SignedIn) => {
    if (answer.recoveryCodes.length > 0) {
      setCodes(answer.recoveryCodes);
    } else {
      onDone();
    }
  };
  return (
    <main className="mx-auto mt-16 max-w-sm space-y-6 rounded border border-line bg-white p-8">
      <h1 className="text-2xl font-semibold">Sign in</h1>
      {codes.length > 0 ? (
        <RecoveryCodes codes={codes} onDone={onDone} />
      ) : (
        <>
          {step === "PASSWORD" && (
            <>
              {companyRefused && (
                <p role="alert" className="text-danger">
                  Your company sign-in didn't work. Ask an admin to add you.
                </p>
              )}
              <PasswordStep onNext={setStep} />
              {options.data?.passwordReset && (
                <button type="button" className="underline" onClick={() => setStep("FORGOT")}>
                  Forgot your password?
                </button>
              )}
              {options.data?.companySignIn && (
                <a className="block underline" href="/oauth2/authorization/company">
                  Sign in with your company account
                </a>
              )}
            </>
          )}
          {step === "FORGOT" && (
            <>
              <ForgotStep />
              <button type="button" className="underline" onClick={() => setStep("PASSWORD")}>
                Back to sign in
              </button>
            </>
          )}
          {step === "NEW_PASSWORD" && <NewPasswordStep onNext={setStep} />}
          {step === "SET_UP_CODE" && <CodeSetup />}
          {(step === "SET_UP_CODE" || step === "CODE") && <CodeStep onDone={signedIn} />}
          {step === "CODE" && (
            <button type="button" className="underline" onClick={() => setStep("RECOVERY")}>
              I don't have my phone
            </button>
          )}
          {step === "RECOVERY" && (
            <>
              <RecoveryStep onNext={setStep} />
              <p className="text-sm text-soft">No codes either? Ask an admin to reset your sign-in.</p>
            </>
          )}
        </>
      )}
    </main>
  );
}
