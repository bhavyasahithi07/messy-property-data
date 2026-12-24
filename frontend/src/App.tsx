import { Link, Route, Routes, useLocation } from "react-router";
import { HousePage } from "./components/HousePage";
import { HousesPage } from "./components/HousesPage";
import { NavBar } from "./components/NavBar";
import { NotFound } from "./components/NotFound";
import { ReportPage } from "./components/ReportPage";
import { ReviewPage } from "./components/ReviewPage";
import { UploadPanel } from "./components/UploadPanel";

export function App() {
  const { pathname } = useLocation();
  const isReport = pathname === "/" || pathname.startsWith("/imports/");

  return (
    <div className="mx-auto max-w-5xl p-4 text-slate-900 sm:p-6">
      <header className="mb-6">
        <h1 className="text-2xl font-semibold">
          <Link to="/">Property data</Link>
        </h1>
        <p className="mt-1 text-slate-600">
          Turns messy property CSVs into data people can trust.
        </p>
        <NavBar />
      </header>
      {/* Hidden and not removed, so an upload isn't lost when changing page. */}
      <div hidden={!isReport}>
        <UploadPanel />
      </div>
      <main>
        <Routes>
          <Route path="/" element={<ReportPage />} />
          <Route path="/imports/:importId" element={<ReportPage />} />
          <Route path="/review" element={<ReviewPage />} />
          <Route path="/houses" element={<HousesPage />} />
          <Route path="/houses/:houseId" element={<HousePage />} />
          <Route path="*" element={<NotFound />} />
        </Routes>
      </main>
    </div>
  );
}
