export default function DataQualityTab({
  recipients,
}) {
  const missingEmail = recipients.filter(
    (r) => !r.email
  );

  const inactive = recipients.filter(
    (r) => !r.is_active
  );

  const emailCounts = {};

  recipients.forEach((r) => {
    if (r.email) {
      emailCounts[r.email] =
        (emailCounts[r.email] || 0) + 1;
    }
  });

  const duplicateEmails =
    Object.entries(emailCounts).filter(
      ([, count]) => count > 1
    );
    
  const activePct =
    recipients.length === 0
      ? 0
      : Math.round(
          (recipients.filter(
            (r) => r.is_active
          ).length /
            recipients.length) *
            100
        );

  const Card = ({
    title,
    value,
    caption,
  }) => (
    <div className="rounded-2xl border border-slate-800 bg-slate-900 p-4">
      <p className="text-sm text-slate-400">
        {title}
      </p>
      <p className="mt-2 text-2xl font-bold">
        {value}
      </p>
      <p className="mt-1 text-xs text-slate-500">
        {caption}
      </p>
    </div>
  );

  return (
    <div className="space-y-6">
      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
        <Card
          title="Missing Email"
          value={missingEmail.length}
          caption="Cannot receive email alerts"
        />

        <Card
          title="Inactive"
          value={inactive.length}
          caption="Excluded from sends"
        />

        <Card
          title="Duplicate Emails"
          value={duplicateEmails.length}
          caption="May send duplicates"
        />

        <Card
          title="Active Coverage"
          value={`${activePct}%`}
          caption="Recipients enabled"
        />
      </div>
    </div>
  );
}