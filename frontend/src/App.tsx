import { Link, Route, Routes } from "react-router";
import { NotFound } from "./components/NotFound";
import { ReportPage } from "./components/ReportPage";
import { UploadPanel } from "./components/UploadPanel";

export function App() {
  return (
    <div className="mx-auto max-w-5xl p-4 text-slate-900 sm:p-6">
      <header className="mb-6">
        <h1 className="text-2xl font-semibold">
          <Link to="/">Property data</Link>
        </h1>
        <p className="mt-1 text-slate-600">
          Turns messy property CSVs into data people can trust.
        </p>
      </header>
      <UploadPanel />
      <main>
        <Routes>
          <Route path="/" element={<ReportPage />} />
          <Route path="/imports/:importId" element={<ReportPage />} />
          <Route path="*" element={<NotFound />} />
        </Routes>
      </main>
    </div>
  );
}
