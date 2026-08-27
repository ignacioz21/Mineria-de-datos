import { useEffect, useState } from "react";
import { useSearchParams } from "react-router-dom";
import { type ResultadoTopico, getTopicos } from "../api/client";
import { EvidenceList } from "../components/EvidenceList";
import { ScoreBadge } from "../components/ScoreBadge";

export function TopicDetailPage() {
  const [searchParams] = useSearchParams();
  const topico = searchParams.get("topico");
  const [resultado, setResultado] = useState<ResultadoTopico | null>(null);
  const [cargando, setCargando] = useState(false);

  useEffect(() => {
    if (!topico) return;
    setCargando(true);
    getTopicos()
      .then((topicos) => setResultado(topicos.find((t) => t.topico === topico) ?? null))
      .finally(() => setCargando(false));
  }, [topico]);

  if (!topico) {
    return (
      <div className="card">
        <h1>Detalle de tópico</h1>
        <p className="text-muted small">Elegí un tópico desde la lista principal para ver el detalle.</p>
      </div>
    );
  }

  return (
    <div className="card">
      <h1>{topico.replace(/_/g, " ")}</h1>
      {cargando && <p className="text-muted small">Cargando…</p>}
      {!cargando && !resultado && <p className="text-muted small">Todavía no hay datos para este tópico.</p>}
      {resultado && (
        <>
          <div className="topic-card__scores">
            <ScoreBadge label="Interés" value={resultado.interes} />
            <ScoreBadge label="Continuidad" value={resultado.continuidad} />
            <ScoreBadge label="Rechazo" value={resultado.rechazo} />
            <ScoreBadge label="Confianza" value={resultado.confianza} />
          </div>
          {resultado.mejoras_sugeridas.length > 0 && (
            <>
              <h2>Mejoras sugeridas</h2>
              <ul>
                {resultado.mejoras_sugeridas.map((m, i) => (
                  <li key={i}>{m.texto}</li>
                ))}
              </ul>
            </>
          )}
          <h2>Evidencia</h2>
          <EvidenceList evidencia={resultado.evidencia} />
        </>
      )}
    </div>
  );
}
