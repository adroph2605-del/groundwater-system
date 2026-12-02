import { useEffect, useState } from "react";
import { api } from "../../services/api";

export default function Predictions() {
  const [rows, setRows] = useState([]);
  const [loading, setLoading] = useState(true);
  const [err, setErr] = useState("");

  useEffect(() => {
    (async () => {
      setLoading(true);
      try {
        const data = await api.listAllPredictions();
        setRows(Array.isArray(data) ? data : data?.items || []);
      } catch (e) {
        setErr(e.message || "Failed to load");
        setRows([]);
      } finally {
        setLoading(false);
      }
    })();
  }, []);

  const getPotentialColor = (potential) => {
    const p = (potential || "").toUpperCase();
    if (p === "HIGH") return "text-green-600 bg-green-50";
    if (p === "MEDIUM") return "text-amber-600 bg-amber-50";
    if (p === "LOW") return "text-red-600 bg-red-50";
    return "text-slate-500 bg-slate-50";
  };

  return (
    <div className="max-w-7xl mx-auto space-y-4">
      <div>
        <h1 className="text-xl font-bold">All Predictions</h1>
        <p className="text-sm text-slate-500">
          Every assessment in the system ({rows.length} total)
        </p>
      </div>

      {err && (
        <p className="text-sm text-red-600 bg-red-50 px-3 py-2 rounded-lg">
          {err}
        </p>
      )}

      <div className="w-full overflow-x-auto rounded-xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900">
        <table className="min-w-[1100px] w-full text-sm">
          <thead className="bg-slate-50 dark:bg-slate-800/50 text-left text-xs text-slate-500">
            <tr>
              <th className="px-3 py-2.5">ID</th>
              <th className="px-3 py-2.5">User</th>
              <th className="px-3 py-2.5">Region</th>
              <th className="px-3 py-2.5">Location</th>
              <th className="px-3 py-2.5">Potential</th>
              <th className="px-3 py-2.5">Depth</th>
              <th className="px-3 py-2.5">pH</th>
              <th className="px-3 py-2.5">Hardness</th>
              <th className="px-3 py-2.5">Conductivity</th>
              <th className="px-3 py-2.5">Date</th>
            </tr>
          </thead>

          <tbody>
            {loading && (
              <tr>
                <td colSpan={10} className="px-3 py-10 text-center text-slate-400">
                  Loading…
                </td>
              </tr>
            )}

            {!loading && rows.length === 0 && (
              <tr>
                <td colSpan={10} className="px-3 py-10 text-center text-slate-400">
                  No predictions found
                </td>
              </tr>
            )}

            {rows.map((p) => (
              <tr
                key={p.id}
                className="border-t border-slate-100 dark:border-slate-800 hover:bg-slate-50 dark:hover:bg-slate-800/40"
              >
                <td className="px-3 py-2.5 text-xs text-slate-500">#{p.id}</td>

                <td className="px-3 py-2.5">
                  <div className="font-medium">
                    {p.user_name || p.user_email || "—"}
                  </div>
                  {p.user_id && (
                    <div className="text-xs text-slate-400">ID: {p.user_id}</div>
                  )}
                </td>

                <td className="px-3 py-2.5 text-xs">
                  {p.region || "—"}
                </td>

                <td className="px-3 py-2.5 text-xs text-slate-600">
                  {p.latitude != null && p.longitude != null
                    ? `${Number(p.latitude).toFixed(4)}, ${Number(p.longitude).toFixed(4)}`
                    : "—"}
                </td>

                <td className="px-3 py-2.5">
                  <span
                    className={`inline-flex px-2 py-0.5 rounded-full text-xs font-medium ${getPotentialColor(
                      p.water_potential || p.potential
                    )}`}
                  >
                    {p.water_potential || p.potential || "—"}
                  </span>
                </td>

                <td className="px-3 py-2.5 text-xs">
                  {p.expected_depth || p.depth || "—"}
                </td>

                <td className="px-3 py-2.5 text-xs">
                  {p.ph != null ? p.ph : "—"}
                </td>

                <td className="px-3 py-2.5 text-xs">
                  {p.total_hardness != null ? p.total_hardness : "—"}
                </td>

                <td className="px-3 py-2.5 text-xs">
                  {p.conductivity != null ? p.conductivity : "—"}
                </td>

                <td className="px-3 py-2.5 text-xs text-slate-500">
                  {p.created_at
                    ? new Date(p.created_at).toLocaleString()
                    : "—"}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}