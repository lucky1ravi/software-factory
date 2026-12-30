/** Saves a text as a file on this device. Every computer opens a .txt with a double click. */
export function saveText(name: string, text: string): void {
  const url = URL.createObjectURL(new Blob([text], { type: "text/plain;charset=utf-8" }));
  const link = document.createElement("a");
  link.href = url;
  link.download = `${name.replace(/[\\/:*?"<>|\s]+/g, " ").trim()}.txt`;
  link.click();
  URL.revokeObjectURL(url);
}

/** Whether it worked: some browsers and some companies don't allow it. */
export async function copyText(text: string): Promise<boolean> {
  try {
    await navigator.clipboard.writeText(text);
    return true;
  } catch {
    return false;
  }
}
