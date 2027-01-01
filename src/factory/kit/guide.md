# The kit: ready-made parts for a prototype

The program puts `kit.css`, your styles, `kit.js` and your scripts into one page. You write only your own files in `prototype/parts/`. Everything is under the name `kit`. The folder `example/` shows a whole small product that uses it: read all of it before you write. Take over how it's built, never its words, colours or pages.

## Files

| File | What is in it |
| --- | --- |
| `1-data.js` | `makeData()` returns fresh sample data. Files run in the order of their names |
| `2-….js`, `3-….js` | The pages, a file for each kind of user |
| `4-start.js` | One call of `kit.app({ … })`, last |
| `look.css` | Only what this product needs and the kit doesn't have |

All scripts share their names, so the same `const` may stand in one file only. A page is a function `(args, data) => html`. It's drawn again after every click, so it only reads the data. What it shows comes from the data, never from numbers typed into the page.

**Safe text:** put `kit.esc(…)` around data that you write into HTML yourself. The parts below do it for their texts. Those marked * take ready HTML.

## `kit.app({ … })`

`name`, `mark` (an icon), `language` ("en-IN"), `currency` ("INR"), `colour` (the main colour), `data: makeData`, `start` (the first page), `today` (leave out: it is today), `phone: true` (a phone app: the preview starts in a phone).

- `who`: the kinds of user, by a short id: `{ title, role, name, line, email, photo, door, home, menu, account, news, saw, newsPage, find, asks, place, dark, foot, site, acts }`.
  - `role` is the exact name under "Users" in the requirements. `door` is the id of its sign-in page, `home` of its first page.
  - `menu`: `[{ title?, items: [{ page, icon, title, phone?, count?, hot? }] }]`. `phone: true`, or a short name, puts it at the bottom on a phone: 3 to 5 of them. `count: () => number`. With only one page there is no menu: the product's name stands at the top, and the page gets the room.
  - `account: () => [items]` is the menu at the name. "Sign out" is added by the kit: never write it yourself.
  - The kit adds a button beside the search that folds the menu away to its pictures, also with Ctrl and B. You do nothing for it.
  - `photo: () => picture` is the person's photo at the top. Where the name can be changed, write `get name() { return kit.data.me.name; }`.
  - `news: () => [{ id, title, text, at, icon, tone?, seen, to or open }]`, the newest first, opens at the bell: "New" stands apart from "Earlier", with a dot, the time and "Mark all as read". `title` says who did what, `text` what it is about, `at` is a date. `saw: (ids) => { … }` sets `seen` in the data. `newsPage: "news"` is the page with all of them: a `kit.table` with the same entries, `row: kit.newsRow` and the views All, New and Earlier. It opens on "All", so that nobody thinks the earlier ones are gone.
  - `find: (text) => [{ title, text, icon, to }]` (search of everything, `text` is in small letters), `foot*: () => html`.
  - `site: true` gives a website: menu at the top, `acts: () => [buttons]` on the right, `foot` at the bottom. Leave out `email` if nobody is signed in.
- `pages`: `id: { title, who, view, door?, under?, req?, standard?, of?, args?, prepare?, opens? }`. The id has small letters, digits and single hyphens.
  - `door: true`: a sign-in page without the frame. `under: "users"`: which menu item is marked.
  - `req: "REQ-4"`, or `standard: true` for a page that no requirement asks for by itself.
  - **A state of a page** is a page of its own in the list: `of: "users"` takes over everything, and `prepare: (data) => …` changes the data, `args: ["u7", "payments"]` opens a part, or `opens: ["name", arg]` opens a dialog. Title: "Users: nobody yet".
- `over`: dialogs and side panels: `name: (arg) => ({ title, text, body*, form?, save?, danger?, acts?, panel?, req })`. `panel: true` opens at the side. With `form`, the buttons are Cancel and `save`.
- `does`: what buttons do: `name: (arg) => { … }`. Change `kit.data`, then `kit.toast("…")`. The page is drawn again by itself.
- `tries`: `[{ who, title, to?, do? }]`, for the list "Try what happens when …".
- `paths`: the main path of each kind of user, played by the program: `{ title, start, steps }`, with the steps `click: <exact name>`, `type: <label> = <text>`, `choose: <label> = <option>`, `see: <text>`.

An address is `"page"` or `"page/arg/arg"`, such as `"user/u7/payments"`. An **item** or **button** is `{ title, icon?, to?, open?, do?, arg?, danger?, look?, small?, wide?, off? }`: `to` goes to a page, `open` opens something from `over`, `do` calls something from `does`. `look`: `"main"`, `"danger"`, `"quiet"`. In a list of items, `"-"` is a line.

## Parts

| Part | Use |
| --- | --- |
| `kit.head({ title, text*, acts, path: [["Users", "users"]], lead*, after*, req })` | The top of every page |
| `kit.table({ … })` | Every list. See below |
| `kit.grid(…parts)` | Twelve columns. A part has `size: "w3"` to `"w9"`, and `"w4 half"` for two beside each other on a phone |
| `kit.stat({ title, icon, value, change?, show?, good?, text, trend?, size? })` | A key figure. `good: "down"` when less is better |
| `kit.chart({ id, title, text, acts?, labels, series: [{ title, values }], kind: "bars" or "line", last?, show?, height?, size, none? })` | A chart, at most 4 series. A switch for its time stands in its own head: `acts: [kit.pick({ … })]`. `last` shows the last bar in full colour: name it as what still runs, such as "This week" |
| `kit.split({ parts: [{ title, value, text? }], show? })` | Shares of a whole, 2 to 4 parts |
| `kit.card({ title, text, body*, acts, size, flush?, req })` | A box with a title |
| `kit.todo([{ icon, tone, title, text, acts }])` | What needs this person now. In a card with `flush: true` |
| `kit.facts([[name, value*], …])`, `kit.meter({ title, value, of })` | Facts below each other, and how much is used |
| `kit.tabs({ now, items: [{ id, title, count?, to }] })` | Parts of one page |
| `kit.sections({ now, items: [{ id, icon, title, to }], body* })` | Settings with a menu of topics |
| `kit.rows([{ icon?, title, text, control* }])` with `kit.toggle({ on, label, do, arg })` | Settings lines |
| `kit.offers([{ title, price, per, text, star?, facts?, gets?, menu*?, act }])` | Plans and prices beside each other: three in a row, or four when there are exactly four. `star` marks the recommended one. A name fits on one line: two or three words |
| `kit.pick({ id, label, options: [[value, title]] })`, `kit.picked(id, first)` | A choice such as "30 days, 12 months" |
| `kit.photo({ name, photo, do, title?, text? })` | A person's own photo, with "Upload a photo", "Change photo" and "Remove". `do` names something from `does`, which gets the picture, or "" when it's removed, and saves it in the data. Put it above the form of the profile. `text` says who sees the photo and the name, such as "Your team sees your photo and your name. JPG or PNG, up to 5 MB." If the requirements keep no photo of people, write `kit.photo({ name, none: true, text? })`: it shows the first letters of the name and no buttons. Give nobody a portrait then |
| `kit.portrait(name)` | A drawn photo for a sample person. Give one to each person in `who`, and to about 4 of 10 people in a list |
| `kit.badge(text, tone)`, `kit.person(name, line, photo?)`, `kit.face(name, "s" or "l", photo?)` | States and people. Tones: good, warn, bad, main, "", and `plain` |
| `kit.note({ tone?, icon?, title?, text, acts? })`, `kit.empty({ icon, title, text, acts })`, `kit.says([…])` | A message on the page, an empty place, what will happen |
| `kit.menu({ id, label or title, items: () => […] })`, `kit.button({ … })`, `kit.icon(name, size)` | A menu, a button, an icon |
| `kit.door({ title, text, body*, promise, more, art*?, dark?, place?, back?: [title, to] })` | The page before somebody is signed in. Where the product has a website, `back` leads there: from the logo, and from a link with that title |
| `kit.signIn({ who, links: [[title, to]], note*?, code?: "page" })` | A sign-in that is filled in and works. `code` goes on to a page that asks for a code |
| `kit.form({ id, values, fields, after?*, save })` | See below |

Icons: home chart people person addPerson layers ticket card message mail horn sliders bell calendar sun list inbox send star trash lock block gift eye globe help info shield clock phone screen warning coin growth pulse archive camera edit copy table search plus close check more menu right left down arrowUp arrowDown leave again.

### `kit.table`

`{ id, label, rows, columns, search, find, filters, views, view?, sort, to or open, acts, bulk, name, size, empty, req, few?, short?, box? }`

- The first column is the heading of each card on a phone: put what people know it by there, not a number. Below it the other columns stand in one line without their titles, and only a number (`right`) keeps its title. So show a value that says by itself what it is, such as "Today, 10:00", and hide with `off` what a phone can do without.
- `columns: [{ title, value: (r) => sortable, show?*: (r) => html, right?, off?, still? }]`. `right` for numbers, `off` hides it on a phone, `still` can't be sorted.
- `search: ["name", (r) => r.owner.name]`, `find: "Search by name"`, `filters: [{ title, of: (r) => "Paid", options? }]`, `sort: { by: "Day", down: true }`.
- `views: [{ title, of: (r) => true, tone?, sort? }]`: tabs with numbers above the table. The first one is open at the start, so begin with what people need today, and end with "All". `view` comes from the address, so that `"payments/Failed"` opens it. Where one line is too short for them, as on a phone, they take the next.
- `to: (r) => "user/" + r.id` opens a page, `open: "plan"` a dialog. `acts: (r) => [items]` is the row's menu. `bulk: [{ title, icon, do or open }]` works for a selection: `arg` then has all ids with commas. Offer only what fits the chosen rows, with its number, such as "Begin work (3)": `bulk: (rows) => [...]` gets them, and an entry that is `0` or `false` is left out.
- `row: (r) => "<li data-key=…>…</li>"` draws the entries as you like, for something like tasks. Then `orders: [{ title, value, down? }]` replaces the sorting by column.
- **At least 60 rows**, and hundreds where real life has hundreds: the program searches, sorts, filters and turns pages. If there can never be many, say why: `few: "A shop has three plans"`.
- `short: true` is for the five latest entries inside another page. `box: "w7"` is its width in a grid.

### `kit.form`

`fields: [{ name, title, type?, like?, hint?, missing?, check?, free?, when?, before?, options? }]`. Two in an inner list stand beside each other. Types: text, email, password, date, time, number, `long`, `select` (`options: [[value, title]]`), `options` (cards: `[[value, title, small, off]]`, `off` for one that can't be chosen now, or a function of the values that returns them), `chips` (the same as small tiles, for many short choices such as days and times), `check` (`title*`). A dialog or panel shows its button and what is chosen without scrolling on a laptop: use `select` or `chips` where cards would make it long. `check: (value, all) => ""` or what is wrong. `free: true` may stay empty. `after: (values) => html` shows a preview or the button `kit.button({ title, look: "main", form: id })`. `save: (values) => { … }` gets text; return `false` to stay open.

## Small helpers

`kit.day(-3, 9, 30)` (a date near today), `kit.date`, `kit.time`, `kit.near` ("Tomorrow"), `kit.ago`, `kit.apart(date)` (days from today), `kit.number`, `kit.money`, `kit.random(seed)` with `.next() .int(a, b) .pick(list) .chance(0.2)`, `kit.go("page")`, `kit.show("dialog", arg)`, `kit.hide()`, `kit.toast(text, { undo: () => … })`, `kit.enter("user")` (signs in), `kit.href("page/arg")`.

## Your own look

Set `colour`. For more, change the variables in `look.css`, such as `:root { --font: …; --r: 6px; --night: #…; --page: #…; }`. For an existing app, set them to its own colours, font and corners, and style `.k-side`, `.k-top` and `.k-btn` until people recognise their app. In a new product, never rearrange or restyle a part of the kit, such as the bell, a table or a dialog: the finished product is built from the same parts, so it wouldn't look like your prototype. If a text doesn't fit into a part, make the text shorter. Your own classes don't start with `k-`. Write phone rules as `@container app (max-width: 820px) { … }`. No picture from the internet: draw with CSS or SVG.
