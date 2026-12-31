import { useQuery } from "@tanstack/react-query";
import { useState } from "react";
import { get } from "../../api/client";
import type { NextStep, SignedIn, SignInOptions } from "../../api/types";
import { Door } from "../../components/Door";
import { Problem } from "../../components/Problem";
import { Note } from "../../kit/parts";
import { CodeSetup } from "./CodeSetup";
import { CodeStep } from "./CodeStep";
import { ForgotStep } from "./ForgotStep";
import { NewPasswordStep } from "./NewPasswordStep";
import { PasswordStep } from "./PasswordStep";
import { RecoveryCodes } from "./RecoveryCodes";
import { RecoveryStep } from "./RecoveryStep";

type Step = NextStep | "PASSWORD" | "RECOVERY" | "FORGOT";

const WORDS: Record<Step, { title: string; text?: string }> = {
  PASSWORD: { title: "Sign in" },
  FORGOT: { title: "Forgot your password?", text: "We send you a link to choose a new one." },
  NEW_PASSWORD: {
    title: "Choose your own password",
    text: "The one that you have was set by somebody else.",
  },
  SET_UP_CODE: {
    title: "Set up your phone",
    text: "Scan this with an authenticator app. From then on, it shows you a code for each sign-in.",
  },
  CODE: { title: "One more step", text: "Open the authenticator app on your phone." },
  RECOVERY: { title: "Sign in without your phone", text: "Then you set up the new one." },
};
const SAVE_CODES = {
  title: "Save your recovery codes",
  text: "If you lose your phone, one of these codes lets you in. Keep them somewhere safe, apart from your password. They are not shown again.",
};

interface Props {
  onDone: () => void;
  /** Whether the recovery codes are on the page. */
  onCodes: (shown: boolean) => void;
  /** The sign-in ended in the middle of work. */
  ended?: boolean;
}

export function SignInPage({ onDone, onCodes, ended }: Props) {
  const options = useQuery({
    queryKey: ["sign-in-options"],
    queryFn: () => get<SignInOptions>("/api/sign-in/options"),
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
      onCodes(true);
    } else {
      onDone();
    }
  };
  return (
    <Door {...(codes.length > 0 ? SAVE_CODES : WORDS[step])}>
      {ended && (
        <Note icon="clock" title="Your sign-in has ended.">
          Sign in to go on where you were. What you typed is still there.
        </Note>
      )}
      {codes.length > 0 ? (
        <RecoveryCodes
          codes={codes}
          onDone={() => {
            onCodes(false);
            onDone();
          }}
        />
      ) : (
        <>
          {step === "PASSWORD" && (
            <>
              {companyRefused && (
                <Note tone="bad">Your company sign-in didn't work. Ask an admin to add you.</Note>
              )}
              {/* Without it, nobody would know that there may be another way in. */}
              <Problem error={options.error} onRetry={() => void options.refetch()} />
              <PasswordStep onNext={setStep} />
              {options.data?.passwordReset && (
                <button type="button" className="k-link" onClick={() => setStep("FORGOT")}>
                  Forgot your password?
                </button>
              )}
              {options.data?.companySignIn && (
                <a className="k-link" href="/oauth2/authorization/company" target={ended ? "_blank" : undefined}>
                  Sign in with your company account
                </a>
              )}
              {/* That login leaves the page, and what was typed would be gone. */}
              {options.data?.companySignIn && ended && (
                <p className="k-quiet">It opens in a new tab. Come back here afterwards.</p>
              )}
            </>
          )}
          {step === "FORGOT" && <ForgotStep />}
          {step === "NEW_PASSWORD" && <NewPasswordStep onNext={setStep} />}
          {step === "SET_UP_CODE" && <CodeSetup />}
          {(step === "SET_UP_CODE" || step === "CODE") && <CodeStep onDone={signedIn} />}
          {step === "CODE" && (
            <button type="button" className="k-link" onClick={() => setStep("RECOVERY")}>
              I don't have my phone
            </button>
          )}
          {step === "RECOVERY" && (
            <>
              <RecoveryStep onNext={setStep} />
              <button type="button" className="k-link" onClick={() => setStep("CODE")}>
                I have my phone
              </button>
              <p className="k-quiet">No codes either? Ask an admin to reset your sign-in.</p>
            </>
          )}
          {/* Also after ten minutes at one step, when the password is needed again. */}
          {step !== "PASSWORD" && (
            <button type="button" className="k-link" onClick={() => setStep("PASSWORD")}>
              {step === "FORGOT" ? "Back to sign in" : "Start again"}
            </button>
          )}
        </>
      )}
    </Door>
  );
}
