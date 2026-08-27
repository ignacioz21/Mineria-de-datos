import { useEffect, useState } from "react";
import {
  type ResultadoTopico,
  type SugerenciaEncuesta,
  getProximaEncuesta,
  getTopicos,
  postConfirmarEncuesta,
} from "../api/client";
import { TopicCard } from "../components/TopicCard";
import "./TopicsPage.css";

export function TopicsPage() {
  const [topicos, setTopicos] = useState<ResultadoTopico[]>([]);
  const [cargando, setCargando] = useState(false);
  const [sugerencia, setSugerencia] = useState<SugerenciaEncuesta | null>(null);
  const [buscandoSugerencia, setBuscandoSugerencia] = useState(false);
  const [confirmando, setConfirmando] = useState(false);

  async function refrescar() {
    setCargando(true);
    try {
      setTopicos(await getTopicos());
    } finally {
      setCargando(false);
    }
  }

  useEffect(() => {
    refrescar();
  }, []);

  async function onSugerirEncuesta() {
    setBuscandoSugerencia(true);
    try {
      setSugerencia(await getProximaEncuesta());
    } finally {
      setBuscandoSugerencia(false);
    }
  }

  async function onConfirmarPublicacion() {
    if (!sugerencia?.pregunta || !sugerencia.topico) return;
    setConfirmando(true);
    try {
      await postConfirmarEncuesta(sugerencia.pregunta, sugerencia.opciones, sugerencia.topico);
      setSugerencia(null);
      await refrescar();
    } finally {
      setConfirmando(false);
    }
  }

  return (
    <div className="topics">
      <section className="card">
        <h1>Tópicos</h1>
        {cargando && topicos.length === 0 && <p className="text-muted small">Cargando…</p>}
        {!cargando && topicos.length === 0 && (
          <p className="text-muted small">
            Todavía no hay resultados. Corré el pipeline (<code>python -m app.pipeline.run</code>) después
            de generar mensajes en el simulador.
          </p>
        )}
        <div className="topics__grid">
          {topicos.map((t) => (
            <TopicCard key={t.topico} resultado={t} />
          ))}
        </div>
      </section>

      <section className="card">
        <h2>Próxima encuesta sugerida</h2>
        <p className="text-muted small">
          El sistema prioriza el tópico con menos datos u opiniones más divididas.
        </p>
        {!sugerencia && (
          <button type="button" className="btn-primary" onClick={onSugerirEncuesta} disabled={buscandoSugerencia}>
            {buscandoSugerencia ? "Pensando…" : "Sugerir próxima encuesta"}
          </button>
        )}
        {sugerencia && !sugerencia.pregunta && (
          <div className="sugerencia">
            <p className="text-muted small">{sugerencia.justificacion}</p>
            <button type="button" onClick={() => setSugerencia(null)}>
              Entendido
            </button>
          </div>
        )}
        {sugerencia?.pregunta && (
          <div className="sugerencia">
            <p className="badge">{sugerencia.topico?.replace(/_/g, " ")}</p>
            <p className="sugerencia__pregunta">{sugerencia.pregunta}</p>
            <ul className="sugerencia__opciones">
              {sugerencia.opciones.map((op) => (
                <li key={op}>{op}</li>
              ))}
            </ul>
            <p className="text-muted small">{sugerencia.justificacion}</p>
            <div className="sugerencia__acciones">
              <button type="button" className="btn-primary" onClick={onConfirmarPublicacion} disabled={confirmando}>
                {confirmando ? "Confirmando…" : "Ya la publiqué en WhatsApp"}
              </button>
              <button type="button" onClick={() => setSugerencia(null)}>
                Descartar
              </button>
            </div>
          </div>
        )}
      </section>
    </div>
  );
}
