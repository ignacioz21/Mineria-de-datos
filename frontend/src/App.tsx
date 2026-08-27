import { NavLink, Route, Routes } from "react-router-dom";
import "./App.css";
import { SimuladorPage } from "./pages/SimuladorPage";
import { StatsPage } from "./pages/StatsPage";
import { TopicDetailPage } from "./pages/TopicDetailPage";
import { TopicsPage } from "./pages/TopicsPage";

function App() {
  return (
    <>
      <nav>
        <NavLink to="/">Tópicos</NavLink>
        <NavLink to="/topicos/detalle">Detalle</NavLink>
        <NavLink to="/estadisticas">Estadísticas</NavLink>
        <NavLink to="/simulador">Simulador</NavLink>
      </nav>
      <main>
        <Routes>
          <Route path="/" element={<TopicsPage />} />
          <Route path="/topicos/detalle" element={<TopicDetailPage />} />
          <Route path="/estadisticas" element={<StatsPage />} />
          <Route path="/simulador" element={<SimuladorPage />} />
        </Routes>
      </main>
    </>
  );
}

export default App;
