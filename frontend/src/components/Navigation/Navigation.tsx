import { BookOpen, Home, MessageSquare, Search, ShieldCheck, Users } from "lucide-react";

const items = [
  { id: "home", label: "Home", icon: Home },
  { id: "assistant", label: "Assistant", icon: MessageSquare },
  { id: "find", label: "Find Standard", icon: Search },
  { id: "certification", label: "Certification", icon: ShieldCheck },
  { id: "consumer", label: "Consumer Help", icon: Users }
];

export function Navigation({ page, setPage }: { page: string; setPage: (page: string) => void }) {
  return (
    <header className="topbar">
      <button className="brand" onClick={() => setPage("home")} aria-label="Go to home">
        <BookOpen size={24} />
        <span>
          <strong>BIS SmartAssist</strong>
          <small>Understand Standards. Simplify Compliance.</small>
        </span>
      </button>
      <nav aria-label="Primary navigation">
        {items.map((item) => {
          const Icon = item.icon;
          return (
            <button key={item.id} className={page === item.id ? "nav-item active" : "nav-item"} onClick={() => setPage(item.id)}>
              <Icon size={18} aria-hidden="true" />
              <span>{item.label}</span>
            </button>
          );
        })}
      </nav>
    </header>
  );
}
