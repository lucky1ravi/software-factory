export interface Attached {
  name: string;
  data: string;
}

export const MOST_BYTES = 4_000_000;
export const KINDS = ".png,.jpg,.jpeg,.gif,.webp,.pdf,.docx,.md,.txt,.csv";

/** The content of each file as Base64, which is how it travels to the app. */
export function readFiles(files: File[]): Promise<Attached[]> {
  return Promise.all(
    files.map(
      (file) =>
        new Promise<Attached>((resolve, reject) => {
          const reader = new FileReader();
          reader.onload = () => resolve({ name: file.name, data: String(reader.result).split(",")[1] ?? "" });
          reader.onerror = () => reject(new Error(`${file.name} can't be read.`));
          reader.readAsDataURL(file);
        }),
    ),
  );
}
