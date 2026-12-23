import { useState } from "react";
import type { NextStep, SignedIn } from "../../api/types";
import { CodeSetup } from "./CodeSetup";
import { CodeStep } from "./CodeStep";
import { NewPasswordStep } from "./NewPasswordStep";
import { PasswordStep } from "./PasswordStep";
import { RecoveryCodes } from "./RecoveryCodes";
import { RecoveryStep } from "./RecoveryStep";

export function SignInPage({ onDone }: { onDone: () => void }) {
  const [step, setStep] = useState<NextStep | "PASSWORD" | "RECOVERY">("PASSWORD");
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
          {step === "PASSWORD" && <PasswordStep onNext={setStep} />}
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
