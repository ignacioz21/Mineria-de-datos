interface EvidenceListProps {
  evidencia: string[];
}

export function EvidenceList({ evidencia }: EvidenceListProps) {
  if (evidencia.length === 0) {
    return <p className="text-muted small">Todavía no hay evidencia para este tópico.</p>;
  }
  return (
    <ul className="evidence-list">
      {evidencia.map((texto, i) => (
        <li key={i}>{texto}</li>
      ))}
    </ul>
  );
}
