import { TopicScoreChart } from "../components/charts/TopicScoreChart";

export function StatsPage() {
  // TODO: cargar getEstadisticas() de ../api/client y mostrar gráficas reales
  return (
    <div className="card">
      <h1>Estadísticas</h1>
      <TopicScoreChart />
    </div>
  );
}
