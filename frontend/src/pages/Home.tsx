import { ArrowRight, Factory, GraduationCap, ShieldCheck, Users } from "lucide-react";

export function Home({ setPage }: { setPage: (page: string) => void }) {
  const audiences = [
    { icon: Factory, title: "For MSMEs", text: "Describe a product and inspect potential standards with visible evidence." },
    { icon: ShieldCheck, title: "For Manufacturers", text: "Separate possible standard matches from verified certification/QCO facts." },
    { icon: Users, title: "For Consumers", text: "Understand hallmarking, HUID, marks, and complaint guidance." },
    { icon: GraduationCap, title: "For Students", text: "Explore a transparent RAG pipeline built for trust and low cost." }
  ];
  return (
    <main className="home">
      <section className="hero">
        <div>
          <p className="eyebrow">Evidence-backed AI for BIS Standards & Services</p>
          <h1>AI-Powered Intelligence for Indian Standards</h1>
          <p>Find relevant standards, understand BIS services, and navigate compliance with evidence-backed AI.</p>
          <div className="hero-actions">
            <button onClick={() => setPage("assistant")}>Ask BIS SmartAssist <ArrowRight size={18} /></button>
            <button className="secondary" onClick={() => setPage("find")}>Find My Standard</button>
          </div>
        </div>
        <div className="signal-panel" aria-label="System principles">
          <strong>No Evidence → No Factual Claim</strong>
          <span>Exact lookup</span>
          <span>Hybrid retrieval</span>
          <span>Visible citations</span>
          <span>Demo Mode clearly labeled</span>
        </div>
      </section>
      <section className="audience-grid">
        {audiences.map((item) => {
          const Icon = item.icon;
          return (
            <article className="audience-card" key={item.title}>
              <Icon size={24} />
              <h2>{item.title}</h2>
              <p>{item.text}</p>
            </article>
          );
        })}
      </section>
    </main>
  );
}
