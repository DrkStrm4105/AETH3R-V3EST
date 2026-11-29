import { Switch, Route } from "wouter";
import { queryClient } from "./lib/queryClient";
import { QueryClientProvider } from "@tanstack/react-query";
import { Toaster } from "@/components/ui/toaster";
import { TooltipProvider } from "@/components/ui/tooltip";
import { EntropyThemeProvider } from "@/contexts/EntropyThemeContext";
import OSPage from "@/pages/os-simulation";
import Marketplace from "@/pages/marketplace";
import QuantumGaming from "@/pages/quantum-gaming";
import QuantumVisualizer from "@/pages/quantum-visualizer";
import Observatory from "@/pages/observatory";
import HelpPage from "@/pages/help";
import EconomyDashboard from "@/pages/economy-dashboard";
import UltrasoundPage from "@/pages/ultrasound";
import NotFound from "@/pages/not-found";

function Router() {
  return (
    <Switch>
      <Route path="/" component={OSPage} />
      <Route path="/os" component={OSPage} />
      <Route path="/os-simulation" component={OSPage} />
      <Route path="/marketplace" component={Marketplace} />
      <Route path="/gaming" component={QuantumGaming} />
      <Route path="/visualizer" component={QuantumVisualizer} />
      <Route path="/observatory" component={Observatory} />
      <Route path="/help" component={HelpPage} />
      <Route path="/economy" component={EconomyDashboard} />
      <Route path="/ultrasound" component={UltrasoundPage} />
      <Route component={NotFound} />
    </Switch>
  );
}

function App() {
  return (
    <QueryClientProvider client={queryClient}>
      <EntropyThemeProvider>
        <TooltipProvider>
          <Toaster />
          <Router />
        </TooltipProvider>
      </EntropyThemeProvider>
    </QueryClientProvider>
  );
}

export default App;
