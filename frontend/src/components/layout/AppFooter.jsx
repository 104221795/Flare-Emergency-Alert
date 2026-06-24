export default function AppFooter() {
  return (
    <footer className="border-t border-slate-800 bg-slate-950 px-4 py-6 text-center text-xs text-slate-500">
      <div className="flex flex-col items-center gap-2 sm:flex-row sm:justify-center sm:gap-3">
        <span>© 2026 Flare</span>
        <span className="hidden sm:inline">·</span>
        <span>Emergency Communication System</span>
        <span className="hidden sm:inline">·</span>
        <a
          href="mailto:emergency@solareclipse.observer"
          className="text-slate-400 underline hover:text-white"
        >
          emergency@solareclipse.observer
        </a>
      </div>
    </footer>
  );
}