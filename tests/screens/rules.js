// More rules for a page, beside those for accessibility. Each rule gives one line for each fault.

const said = (it) => (it.getAttribute("aria-label") || it.textContent.trim() || it.tagName).slice(0, 50);

/** What a person sees but can't click, because something else lies over it, perhaps unseen. */
function covered() {
  // While a window lies over the page, only what is in it can be used.
  const page = [...document.querySelectorAll("dialog[open]")].at(-1) ?? document;
  const found = [];
  for (const it of page.querySelectorAll("a[href], button, input, select, textarea, summary")) {
    if (it.disabled || !it.checkVisibility({ opacityProperty: true, visibilityProperty: true })) continue;
    it.scrollIntoView({ block: "center", inline: "nearest" });
    const box = it.getClientRects()[0];
    if (!box?.width) continue;
    const hit = document.elementFromPoint(box.left + box.width / 2, box.top + box.height / 2);
    const own = [it, ...(it.labels ?? [])].some((one) => one.contains(hit));
    if (!own) found.push(`"${said(it)}" can't be clicked: ${hit ? `"${said(hit.closest("a, button") ?? hit)}" lies over it` : "it is out of sight"}`);
  }
  window.scrollTo(0, 0);
  return found;
}

const FLOWS = ["block", "list-item", "flow-root"];

/** Text that goes on in the next line, although the next word still has room in this one. */
function shortLines() {
  const found = [];
  for (const it of document.querySelectorAll("h1, h2, h3, p, li, dt, dd, span, summary")) {
    const style = getComputedStyle(it);
    if (!FLOWS.includes(style.display) || style.whiteSpace !== "normal" || style.textAlign === "center" || !it.checkVisibility()) continue;
    if ([...it.querySelectorAll("*")].some((one) => getComputedStyle(one).display !== "inline")) continue;
    // Its line may go as far as the box around it does, not only as far as its own.
    const around = it.parentElement;
    const its = getComputedStyle(around);
    let end = it.getBoundingClientRect().right - parseFloat(style.paddingRight);
    if (FLOWS.includes(its.display)) end = Math.max(end, around.getBoundingClientRect().right - parseFloat(its.paddingRight));
    const words = [];
    const texts = document.createTreeWalker(it, NodeFilter.SHOW_TEXT);
    while (texts.nextNode()) {
      for (const { 0: word, index } of texts.currentNode.data.matchAll(/\S+/g)) {
        const range = document.createRange();
        range.setStart(texts.currentNode, index);
        range.setEnd(texts.currentNode, index + word.length);
        const [box] = range.getClientRects();
        if (box?.width) words.push({ word, box });
      }
    }
    // The space between two words, and a little for browsers that count differently.
    const early = words.findIndex(({ box }, at) => at > 0 && box.top >= words[at - 1].box.bottom - 2 && words[at - 1].box.right + box.width + 12 < end);
    if (early > 0) found.push(`the line ends after "${words.slice(0, early).map((one) => one.word).join(" ").slice(-50)}", but "${words[early].word}" still fits`);
  }
  return found;
}

/** An empty strip at the left: something wide begins further in, and nothing stands beside it. */
function strips() {
  const main = document.querySelector("main");
  const half = main.getBoundingClientRect().width / 2;
  const found = [];
  for (const it of main.querySelectorAll("*")) {
    const box = it.getBoundingClientRect();
    const { display, position } = getComputedStyle(it);
    if (box.width <= half || display.startsWith("inline") || ["absolute", "fixed"].includes(position) || !it.checkVisibility()) continue;
    const around = it.parentElement;
    const { paddingLeft, borderLeftWidth } = getComputedStyle(around);
    const empty = box.left - around.getBoundingClientRect().left - parseFloat(paddingLeft) - parseFloat(borderLeftWidth);
    if (empty <= 48) continue;
    const beside = [...around.children].map((one) => one.getBoundingClientRect()).some((one) => one.width > 0 && one.right <= box.left + 1);
    if (!beside) found.push(`an empty strip of ${Math.round(empty)} pixels at the left of "${said(it)}"`);
  }
  return found;
}
