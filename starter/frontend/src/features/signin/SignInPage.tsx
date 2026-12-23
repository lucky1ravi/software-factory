import { useState } from "react";
import type { NextStep } from "../../api/types";
import { CodeSetup } from "./CodeSetup";
import { CodeStep } from "./CodeStep";
import { NewPasswordStep } from "./NewPasswordStep";
import { PasswordStep } from "./PasswordStep";

export function SignInPage({ onDone }: { onDone: () => void }) {
  const [step, setStep] = useState<NextStep | "PASSWORD">("PASSWORD");
  return (
    <main className="mx-auto mt-16 max-w-sm space-y-6 rounded border border-line bg-white p-8">
      <h1 className="text-2xl font-semibold">Sign in</h1>
      {step === "PASSWORD" && <PasswordStep onNext={setStep} />}
      {step === "NEW_PASSWORD" && <NewPasswordStep onNext={setStep} />}
      {step === "SET_UP_CODE" && <CodeSetup />}
      {(step === "SET_UP_CODE" || step === "CODE") && <CodeStep onDone={onDone} />}
    </main>
  );
}
