import { BadgeCheck, MessageCircleWarning, SearchCheck, ShieldQuestion } from "lucide-react";
import { ChatPanel } from "../components/Chat/ChatPanel";

export function ConsumerHelp() {
  return (
    <main className="info-page">
      <section className="info-header">
        <h1>Consumer Help</h1>
        <p>Simple guidance for hallmark/HUID checks, BIS mark questions, product complaints, and safe next steps.</p>
      </section>
      <section className="scheme-row">
        {[
          { icon: SearchCheck, title: "Hallmark / HUID" },
          { icon: MessageCircleWarning, title: "Product complaint" },
          { icon: BadgeCheck, title: "BIS mark information" },
          { icon: ShieldQuestion, title: "Consumer guidance" }
        ].map((item) => {
          const Icon = item.icon;
          return <article className="mini-card" key={item.title}><Icon size={22} /><span>{item.title}</span></article>;
        })}
      </section>
      <ChatPanel />
    </main>
  );
}
