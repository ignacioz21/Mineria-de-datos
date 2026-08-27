const API_BASE_URL = import.meta.env.VITE_API_BASE_URL ?? "http://localhost:8000";

export interface Encuesta {
  _id: string;
  wa_poll_id: string;
  pregunta: string;
  opciones: string[];
  topico: string | null;
  publicada_en: string;
  estado: string;
  origen: "simulador" | "whatsapp";
}

export interface MejoraSugerida {
  texto: string;
  score: number;
}

export interface ResultadoTopico {
  _id: string;
  topico: string;
  actualizado_en: string;
  interes: number;
  continuidad: number;
  rechazo: number;
  confianza: number;
  ambiguedad: number;
  mejoras_sugeridas: MejoraSugerida[];
  evidencia: string[];
}

export interface SugerenciaEncuesta {
  topico: string | null;
  pregunta: string | null;
  opciones: string[];
  score?: number;
  confianza?: number;
  ambiguedad?: number;
  justificacion: string;
}

export interface Mensaje {
  _id: string;
  wa_message_id: string;
  wa_from: string;
  tipo: string;
  texto: string | null;
  encuesta_id: string | null;
  topico: string | null;
  sentimiento: string | null;
  timestamp_wa: string;
  creado_en: string;
  procesado: boolean;
  origen: "simulador" | "whatsapp";
}

async function get<T>(path: string): Promise<T> {
  const response = await fetch(`${API_BASE_URL}${path}`);
  if (!response.ok) {
    throw new Error(`GET ${path} failed: ${response.status}`);
  }
  return response.json() as Promise<T>;
}

async function post<T>(path: string, body: unknown): Promise<T> {
  const response = await fetch(`${API_BASE_URL}${path}`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
  });
  if (!response.ok) {
    throw new Error(`POST ${path} failed: ${response.status}`);
  }
  return response.json() as Promise<T>;
}

export function getHealth() {
  return get<{ status: string }>("/health");
}

export function getTopicos() {
  return get<ResultadoTopico[]>("/topicos");
}

export function getEstadisticas() {
  return get<Record<string, unknown>>("/estadisticas");
}

export function getProximaEncuesta() {
  return get<SugerenciaEncuesta>("/pipeline/proxima-encuesta");
}

export function postConfirmarEncuesta(pregunta: string, opciones: string[], topico: string) {
  return post<Encuesta>("/pipeline/confirmar-encuesta", { pregunta, opciones, topico });
}

export function getEncuestas() {
  return get<Encuesta[]>("/encuestas");
}

export function getSimMensajes() {
  return get<Mensaje[]>("/simulador/mensajes");
}

export function postSimEncuesta(pregunta: string, opciones: string[]) {
  return post<Encuesta>("/simulador/encuestas", { pregunta, opciones });
}

export function postSimMensaje(usuario: string, texto: string, encuesta_id?: string) {
  return post<Mensaje>("/simulador/mensajes", { usuario, texto, encuesta_id });
}

export function postSimVoto(
  usuario: string,
  tipo: "voto" | "reaccion",
  valor: string,
  encuesta_id?: string,
  mensaje_id?: string,
) {
  return post("/simulador/votos", { usuario, tipo, valor, encuesta_id, mensaje_id });
}
