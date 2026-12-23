# How we write code: React and TypeScript

Use only what the app already has.

## Components
- Functions with hooks only.
- One component in each file, and the file has its name (`OrderList.tsx`).
- Name the shape of the props with `interface Props` above the component.

## TypeScript
- Strict mode. No `any`: use `unknown` and narrow it.
- `interface` for object shapes, `type` for unions.

## State
- State of one screen part: `useState` or `useReducer`.
- Data from a server: TanStack Query, not `useEffect` with `useState`.
- Pass a value through at most two or three layers. After that, use Context.

## Folders
- One folder per feature (`features/orders/`), with its components, hooks and types.
- Shared logic goes into a hook named `useX`.

## Tests
- React Testing Library with Vitest or Jest. Test what a person sees and does.

## Safety and use by everyone
- An error boundary around each screen.
- Real buttons, labels and headings, so that a keyboard and a screen reader work.
- Never put text from people into the page as HTML. If there is no other way, clean it with DOMPurify first.
