import { cn } from "../lib/utils";

export default function DataTable({ columns, data, className }) {
  return (
    <div className={cn("overflow-x-auto w-full", className)}>
      <table className="w-full text-left border-collapse">
        <thead>
          <tr className="border-b border-white/10">
            {columns.map((col, i) => (
              <th 
                key={i} 
                className={cn(
                  "py-3 px-4 font-label-sm text-label-sm text-slate-400 uppercase tracking-wider whitespace-nowrap",
                  col.className
                )}
              >
                {col.header}
              </th>
            ))}
          </tr>
        </thead>
        <tbody className="divide-y divide-white/5">
          {data.length === 0 ? (
            <tr>
              <td colSpan={columns.length} className="py-8 text-center text-slate-400 font-body-md">
                No data available
              </td>
            </tr>
          ) : (
            data.map((row, rowIndex) => (
              <tr key={rowIndex} className="data-table-row transition-colors">
                {columns.map((col, colIndex) => (
                  <td 
                    key={colIndex} 
                    className={cn("py-3 px-4 font-body-md text-slate-200", col.className)}
                  >
                    {col.cell ? col.cell(row) : row[col.accessor]}
                  </td>
                ))}
              </tr>
            ))
          )}
        </tbody>
      </table>
    </div>
  );
}
