import type { ChatResponse } from "../types";

const API_BASE = import.meta.env.VITE_API_BASE || "http://localhost:8000/api";

export async function askSmartAssist(query: string, language: "en" | "hi"): Promise<ChatResponse> {
  const response = await fetch(`${API_BASE}/chat`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ query, language })
  });
  if (!response.ok) throw new Error("Something went wrong while retrieving BIS information.");
  return response.json();
}

export async function searchStandard(payload: {
  product_name?: string;
  product_description: string;
  material?: string;
  application?: string;
  intended_use?: string;
  language: "en" | "hi";
}): Promise<ChatResponse> {
  const response = await fetch(`${API_BASE}/search-standard`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload)
  });
  if (!response.ok) throw new Error("Something went wrong while retrieving BIS information.");
  return response.json();
}
