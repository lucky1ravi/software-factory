import { useMutation } from "@tanstack/react-query";
import { remove, putFile } from "../../api/client";
import type { Me } from "../../api/types";
import { useKit } from "../../kit/Kit";
import { Action, Face, Icon, Note } from "../../kit/parts";
import { MOST_MB, photoAt, square } from "../../kit/photo";

/** The person's photo, with what they can do about it. */
export function PhotoCard({ me, onChanged }: { me: Me; onChanged: (now: Me) => void }) {
  const { tell } = useKit();
  const save = useMutation({
    mutationFn: async (file: File | null) =>
      file ? putFile<Me>("/api/me/photo", await square(file)) : remove<Me>("/api/me/photo"),
    onSuccess: (now, file) => {
      onChanged(now);
      tell(file ? "Your photo is saved" : "Your photo is removed");
    },
  });
  return (
    <div style={{ display: "grid", gap: 14 }}>
      <div className="k-photo">
        <Face name={me.name} photo={photoAt(me.photo)} size="xl" />
        <div>
          <p>
            Others see it beside your name. JPG, PNG or WebP, up to {MOST_MB} MB. Without one, the first letters of your
            name are shown.
          </p>
          <div className="k-acts">
            <label className="k-btn small" aria-disabled={save.isPending}>
              <Icon name="camera" size={17} />
              {save.isPending ? "Saving…" : me.photo ? "Change photo" : "Upload a photo"}
              <input
                type="file"
                className="k-hide"
                accept="image/jpeg,image/png,image/webp"
                disabled={save.isPending}
                onChange={(event) => {
                  const file = event.target.files?.[0];
                  // So that the same file can be chosen again after a fault.
                  event.target.value = "";
                  if (file) {
                    save.mutate(file);
                  }
                }}
              />
            </label>
            {me.photo && (
              <Action small look="quiet" icon="trash" disabled={save.isPending} onClick={() => save.mutate(null)}>
                Remove
              </Action>
            )}
          </div>
        </div>
      </div>
      {save.error && <Note tone="bad">{save.error.message}</Note>}
    </div>
  );
}
