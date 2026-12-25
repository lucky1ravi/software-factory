import type { ReactNode } from "react";

import type { Question } from "../../api/types";
import { NONE, OWN, parts, same, suggestedTicks, type Reply } from "./answers";

/** Longer lists than this are a dropdown. */
const MOST_BUTTONS = 5;

interface Props {
  question: Question;
  reply: Reply;
  onChange: (reply: Reply) => void;
}

export default function QuestionField({ question, reply, onChange }: Props) {
  const name = `question-${question.number}`;
  const title = `${question.number}. ${question.question}`;
  const [before, asked, after] = parts(question.question);
  const ticks = suggestedTicks(question);
  const others = question.choices.filter((choice) => !same(choice, question.suggested));
  const options = [
    ...(question.suggested ? [{ value: "", text: question.suggested, recommended: true }] : []),
    ...others.map((choice) => ({ value: choice, text: choice, recommended: false })),
  ];
  const write = (label: string, placeholder: string) => (
    <textarea
      rows={2}
      aria-label={`${label} for question ${question.number}`}
      placeholder={placeholder}
      value={reply.own}
      onChange={(e) => onChange({ ...reply, own: e.target.value })}
    />
  );
  const writeOwn = write("Your own answer", question.suggested ? 'Your answer, or "yes, but …" to change a part' : "Your answer");

  return (
    <fieldset className="space-y-2 border-t border-rule pt-4">
      <legend className="float-left w-full max-w-prose">
        {before && <span className="mb-1 block">{`${before} `}</span>}
        <span className="font-semibold">{`${question.number}. ${asked}`}</span>
        {after && <span className="mt-1 block">{` ${after}`}</span>}
      </legend>
      <div className="clear-both space-y-2">
        {ticks ? (
          <>
            <div className="flex flex-wrap gap-2">
              {question.choices.map((choice) => (
                <Pill key={choice} recommended={ticks.includes(choice)}>
                  <input
                    type="checkbox"
                    className="w-auto"
                    checked={reply.ticked.includes(choice)}
                    onChange={(e) =>
                      onChange({
                        ...reply,
                        ticked: e.target.checked ? [...reply.ticked, choice] : reply.ticked.filter((one) => one !== choice),
                      })
                    }
                  />
                  {choice}
                </Pill>
              ))}
            </div>
            <input
              aria-label={`Something else for question ${question.number}`}
              placeholder="Something else (you can leave this empty)"
              value={reply.own}
              onChange={(e) => onChange({ ...reply, own: e.target.value })}
            />
          </>
        ) : options.length > MOST_BUTTONS ? (
          <>
            <select aria-label={title} value={reply.pick} onChange={(e) => onChange({ ...reply, pick: e.target.value })}>
              {!question.suggested && (
                <option value={NONE} disabled>
                  Choose…
                </option>
              )}
              {options.map((option) => (
                <option key={option.value} value={option.value}>
                  {option.recommended ? `${option.text} (recommended)` : option.text}
                </option>
              ))}
              <option value={OWN}>Something else…</option>
            </select>
            {reply.pick === OWN && writeOwn}
          </>
        ) : (
          <>
            {options.length > 0 && (
              <div className="flex flex-wrap gap-2">
                {[...options, { value: OWN, text: "Something else", recommended: false }].map((option) => (
                  <Pill key={option.value} recommended={option.recommended}>
                    <input
                      type="radio"
                      className="w-auto"
                      name={name}
                      checked={reply.pick === option.value}
                      onChange={() => onChange({ ...reply, pick: option.value })}
                    />
                    {option.text}
                  </Pill>
                ))}
              </div>
            )}
            {reply.pick === OWN && writeOwn}
          </>
        )}
      </div>
    </fieldset>
  );
}

function Pill({ recommended, children }: { recommended: boolean; children: ReactNode }) {
  return (
    <label className="flex min-h-11 max-w-full items-center gap-2 rounded-lg border border-rule px-3 py-1.5 has-[:checked]:border-ink has-[:checked]:bg-soft">
      {children}
      {recommended && <span className="text-sm text-mute">Recommended</span>}
    </label>
  );
}
