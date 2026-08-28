import { ClipboardCheck, Globe2, Landmark, ShieldCheck } from "lucide-react";
import { ChatPanel } from "../components/Chat/ChatPanel";

export function Certification() {
  return (
    <main className="info-page">
      <section className="info-header">
        <h1>Certification Guidance</h1>
        <p>Ask about ISI/product certification, CRS, FMCS, or hallmarking. The assistant will ask for clarification when the scheme cannot be verified from available data.</p>
      </section>
      <section className="scheme-row">
        {[
          { icon: ShieldCheck, title: "ISI/Product Certification" },
          { icon: ClipboardCheck, title: "CRS" },
          { icon: Globe2, title: "FMCS" },
          { icon: Landmark, title: "Hallmarking" }
        ].map((item) => {
          const Icon = item.icon;
          return <article className="mini-card" key={item.title}><Icon size={22} /><span>{item.title}</span></article>;
        })}
      </section>
      <ChatPanel />
    </main>
  );
}
