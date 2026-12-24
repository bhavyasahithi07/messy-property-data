import { NavLink } from "react-router";

const PAGES = [
  { to: "/", label: "Report" },
  { to: "/review", label: "Review" },
  { to: "/houses", label: "Houses" },
];

export function NavBar() {
  return (
    <nav className="mt-4 flex gap-1 border-b border-slate-300">
      {PAGES.map((page) => (
        <NavLink
          key={page.to}
          to={page.to}
          className="flex min-h-11 items-center border-b-2 border-transparent px-4 aria-[current=page]:border-blue-700 aria-[current=page]:font-semibold"
        >
          {page.label}
        </NavLink>
      ))}
    </nav>
  );
}
