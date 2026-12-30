export const MOST_MB = 5;
const SIDE = 512;
const QUALITY = 0.9;

/** Where the photo is, by its id. Without one, the letters of the name are shown. */
export const photoAt = (id: string | null | undefined) => (id ? `/api/photos/${id}` : undefined);

/**
 * Cuts the square out of the middle and makes it small, so that a photo from a phone is sent
 * in a moment. It also turns it the right way up, and the place where it was taken stays out.
 */
export async function square(file: File): Promise<Blob> {
  if (file.size > MOST_MB * 1024 * 1024) {
    throw new Error(`This photo is larger than ${MOST_MB} MB. Choose a smaller one.`);
  }
  let photo: ImageBitmap;
  try {
    photo = await createImageBitmap(file);
  } catch {
    throw new Error("This file isn't a photo that works here. Choose a JPG, PNG or WebP.");
  }
  const side = Math.min(photo.width, photo.height);
  const paper = document.createElement("canvas");
  paper.width = SIDE;
  paper.height = SIDE;
  const pen = paper.getContext("2d");
  if (pen) {
    pen.fillStyle = "#fff";
    pen.fillRect(0, 0, SIDE, SIDE);
    const left = (photo.width - side) / 2;
    const top = (photo.height - side) / 2;
    pen.drawImage(photo, left, top, side, side, 0, 0, SIDE, SIDE);
  }
  photo.close();
  const small = await new Promise<Blob | null>((done) => paper.toBlob(done, "image/jpeg", QUALITY));
  if (!small) {
    throw new Error("This photo can't be used. Choose another one.");
  }
  return small;
}
