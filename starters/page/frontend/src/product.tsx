import type { ReactNode } from "react";

/** The product's name, as its pages and the browser's tab show it. It stands in index.html. */
export const PRODUCT = document.title || "Product";
/** The sign beside the name, such as <Icon name="layers" />. Without one it's the name's first letter. */
export const SIGN: ReactNode = undefined;
