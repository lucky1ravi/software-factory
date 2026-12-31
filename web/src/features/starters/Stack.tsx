import type { Starter } from "../../api/types";

/** The tools by what they are for. The name of a part stands once, above its tools. */
export default function Stack({ tools }: { tools: Starter["stack"] }) {
  const parts = [...new Set(tools.map((tool) => tool.part))];
  return (
    <table className="w-full text-left">
      <thead className="text-sm text-mute">
        <tr>
          <th className="pr-4 pb-2 font-medium">Tool</th>
          <th className="pr-4 pb-2 font-medium max-sm:hidden">What it does</th>
          <th className="pb-2 text-right font-medium">Version</th>
        </tr>
      </thead>
      {parts.map((part) => (
        <tbody key={part}>
          <tr>
            <th colSpan={3} scope="rowgroup" className="border-t border-rule bg-soft px-2 py-1 text-sm font-semibold text-mute">{part}</th>
          </tr>
          {tools.filter((tool) => tool.part === part).map((tool) => (
            <tr key={tool.tool} className="border-t border-rule align-top">
              <td className="py-2 pr-4 pl-2">
                <span className="font-semibold">{tool.tool}</span>
                <span className="block text-mute sm:hidden">{tool.does}</span>
              </td>
              <td className="py-2 pr-4 text-mute max-sm:hidden">{tool.does}</td>
              <td className="py-2 pr-2 text-right whitespace-nowrap tabular-nums">{tool.version}</td>
            </tr>
          ))}
        </tbody>
      ))}
    </table>
  );
}
