import { useEffect, useState } from "react";
import {
  type Encuesta,
  type Mensaje,
  getEncuestas,
  getSimMensajes,
  postSimEncuesta,
  postSimMensaje,
  postSimVoto,
} from "../api/client";
import "./SimuladorPage.css";

const USUARIOS_SIMULADOS = ["Ana", "Luis", "María", "Carlos"];

export function SimuladorPage() {
  const [usuario, setUsuario] = useState(USUARIOS_SIMULADOS[0]);
  const [encuestas, setEncuestas] = useState<Encuesta[]>([]);
  const [mensajes, setMensajes] = useState<Mensaje[]>([]);
  const [cargando, setCargando] = useState(false);

  const [pregunta, setPregunta] = useState("");
  const [opcionesTexto, setOpcionesTexto] = useState("");
  const [textoMensaje, setTextoMensaje] = useState("");

  async function refrescar() {
    setCargando(true);
    try {
      const [enc, msj] = await Promise.all([getEncuestas(), getSimMensajes()]);
      setEncuestas(enc);
      setMensajes(msj);
    } finally {
      setCargando(false);
    }
  }

  useEffect(() => {
    refrescar();
  }, []);

  async function onPublicarEncuesta(e: React.FormEvent) {
    e.preventDefault();
    const opciones = opcionesTexto
      .split(",")
      .map((o) => o.trim())
      .filter(Boolean);
    if (!pregunta || opciones.length < 2) return;
    await postSimEncuesta(pregunta, opciones);
    setPregunta("");
    setOpcionesTexto("");
    await refrescar();
  }

  async function onEnviarMensaje(e: React.FormEvent) {
    e.preventDefault();
    if (!textoMensaje) return;
    await postSimMensaje(usuario, textoMensaje);
    setTextoMensaje("");
    await refrescar();
  }

  async function onVotar(encuesta: Encuesta, opcion: string) {
    await postSimVoto(usuario, "voto", opcion, encuesta.wa_poll_id);
    await refrescar();
  }

  return (
    <div className="simulador">
      <header className="simulador__header">
        <div>
          <h1>Simulador de comunidad WhatsApp</h1>
          <p className="text-muted small">
            Generá encuestas, mensajes y votos de prueba sin depender de WhatsApp real.
          </p>
        </div>
        <div className="simulador__usuario">
          <label>
            Actuando como
            <select value={usuario} onChange={(e) => setUsuario(e.target.value)}>
              {USUARIOS_SIMULADOS.map((u) => (
                <option key={u} value={u}>
                  {u}
                </option>
              ))}
            </select>
          </label>
          <button type="button" onClick={refrescar} disabled={cargando}>
            {cargando ? "Actualizando…" : "Refrescar"}
          </button>
        </div>
      </header>

      <div className="simulador__grid">
        <div className="simulador__col">
          <section className="card">
            <h2>Publicar encuesta</h2>
            <p className="text-muted small">Se publica como si la hubiera mandado el bot.</p>
            <form className="form" onSubmit={onPublicarEncuesta}>
              <label>
                Pregunta
                <input
                  placeholder="¿Qué tema les interesa más?"
                  value={pregunta}
                  onChange={(e) => setPregunta(e.target.value)}
                />
              </label>
              <label>
                Opciones
                <input
                  placeholder="Opción A, Opción B, Opción C"
                  value={opcionesTexto}
                  onChange={(e) => setOpcionesTexto(e.target.value)}
                />
              </label>
              <button type="submit" className="btn-primary">
                Publicar encuesta
              </button>
            </form>
          </section>

          <section className="card">
            <h2>Mandar mensaje</h2>
            <p className="text-muted small">
              Como <strong>{usuario}</strong>.
            </p>
            <form className="form form--row" onSubmit={onEnviarMensaje}>
              <input
                placeholder="Escribí un mensaje…"
                value={textoMensaje}
                onChange={(e) => setTextoMensaje(e.target.value)}
              />
              <button type="submit" className="btn-primary">
                Enviar
              </button>
            </form>
          </section>

          <section className="card">
            <h2>Encuestas activas</h2>
            {encuestas.length === 0 && (
              <p className="text-muted small">No hay encuestas todavía.</p>
            )}
            <ul className="poll-list">
              {encuestas.map((enc) => (
                <li key={enc._id} className="poll">
                  <div className="poll__pregunta">{enc.pregunta}</div>
                  <div className="poll__opciones">
                    {enc.opciones.map((op) => (
                      <button
                        key={op}
                        type="button"
                        className="poll__opcion"
                        onClick={() => onVotar(enc, op)}
                      >
                        {op}
                      </button>
                    ))}
                  </div>
                </li>
              ))}
            </ul>
          </section>
        </div>

        <section className="card simulador__feed">
          <h2>Feed de mensajes</h2>
          {mensajes.length === 0 && <p className="text-muted small">Todavía no hay mensajes.</p>}
          <ul className="feed">
            {mensajes.map((m) => (
              <li key={m._id} className="feed__item">
                <span className="feed__usuario">{m.wa_from}</span>
                <p className="feed__texto">{m.texto}</p>
              </li>
            ))}
          </ul>
        </section>
      </div>
    </div>
  );
}
