import { useState } from "react";
import { Navigation } from "./components/Navigation/Navigation";
import { Assistant } from "./pages/Assistant";
import { Certification } from "./pages/Certification";
import { ConsumerHelp } from "./pages/ConsumerHelp";
import { FindStandard } from "./pages/FindStandard";
import { Home } from "./pages/Home";

export default function App() {
  const [page, setPage] = useState("home");
  return (
    <>
      <Navigation page={page} setPage={setPage} />
      <div className="demo-ribbon">Demo Mode - using curated source data. Replace records with verified official sources before production use.</div>
      {page === "home" && <Home setPage={setPage} />}
      {page === "assistant" && <Assistant />}
      {page === "find" && <FindStandard />}
      {page === "certification" && <Certification />}
      {page === "consumer" && <ConsumerHelp />}
    </>
  );
}
