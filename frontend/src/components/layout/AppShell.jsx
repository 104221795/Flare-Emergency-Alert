import AppHeader from "./AppHeader";
import AppFooter from "./AppFooter";

export default function AppShell({
  children,
  showHeader = true,
  onOpenSidebar,
}) {
  return (
    <div className="flex min-h-screen flex-col bg-slate-950 text-slate-100">
      {showHeader && <AppHeader onOpenSidebar={onOpenSidebar} />}

      <main className="flex flex-1 flex-col px-2 sm:px-4">
        {children}
      </main>

      <AppFooter />
    </div>
  );
}