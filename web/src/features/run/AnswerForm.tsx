import TextForm from "./TextForm";

interface Props {
  disabled: boolean;
  onSend: (text: string) => void;
}

export default function AnswerForm({ disabled, onSend }: Props) {
  return <TextForm label="Your answer" button="Send answer" required look="yours" disabled={disabled} onSend={onSend} />;
}
