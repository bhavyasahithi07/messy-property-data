import { HealthStatus } from "./components/HealthStatus";

export function App() {
  return (
    <main className="mx-auto max-w-2xl p-4 text-slate-900">
      <h1 className="text-2xl font-semibold">Property data</h1>
      <p className="mt-1 mb-6 text-slate-600">
        Turns messy property CSVs into data people can trust.
      </p>
      <HealthStatus />
    </main>
  );
}
