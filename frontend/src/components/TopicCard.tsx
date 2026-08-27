import { Link } from "react-router-dom";
import type { ResultadoTopico } from "../api/client";
import { ScoreBadge } from "./ScoreBadge";

interface TopicCardProps {
  resultado: ResultadoTopico;
}

export function TopicCard({ resultado }: TopicCardProps) {
  return (
    <Link to={`/topicos/detalle?topico=${resultado.topico}`} className="topic-card">
      <h2>{resultado.topico.replace(/_/g, " ")}</h2>
      <div className="topic-card__scores">
        <ScoreBadge label="Interés" value={resultado.interes} />
        <ScoreBadge label="Continuidad" value={resultado.continuidad} />
        <ScoreBadge label="Rechazo" value={resultado.rechazo} />
      </div>
      <p className="text-muted small">Confianza de los datos: {Math.round(resultado.confianza * 100)}%</p>
    </Link>
  );
}
