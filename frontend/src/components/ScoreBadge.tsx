interface ScoreBadgeProps {
  label: string;
  value: number;
}

export function ScoreBadge({ label, value }: ScoreBadgeProps) {
  return (
    <span className="badge">
      {label}: {Math.round(value * 100)}%
    </span>
  );
}
