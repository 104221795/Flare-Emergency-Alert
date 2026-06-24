export default function SectionCard({
  title,
  description,
  children,
  className = "",
}) {
  return (
    <section
      className={`rounded-3xl border border-slate-800 bg-slate-900/80 p-4 shadow-xl shadow-black/10 backdrop-blur sm:p-5 ${className}`}
    >
      {(title || description) && (
        <div>
          {title && (
            <h2 className="text-base font-semibold text-white sm:text-lg">
              {title}
            </h2>
          )}
          {description && (
            <p className="mt-1 text-sm leading-relaxed text-slate-400">
              {description}
            </p>
          )}
        </div>
      )}

      <div className={title || description ? "mt-4" : ""}>
        {children}
      </div>
    </section>
  );
}