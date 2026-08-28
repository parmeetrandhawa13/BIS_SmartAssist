import type { Confidence } from "../../types";

const labels: Record<Confidence, string> = {
  HIGH: "High evidence",
  MEDIUM: "Medium evidence",
  LOW: "Low evidence",
  NO_EVIDENCE: "No evidence"
};

export function ConfidenceBadge({ confidence }: { confidence: Confidence }) {
  return <span className={`confidence confidence-${confidence.toLowerCase()}`}>{labels[confidence]}</span>;
}
