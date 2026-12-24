import axios from "axios";

const api = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL || "http://127.0.0.1:8000",
  headers: {
    "Content-Type": "application/json",
  },
});

export async function sendChatMessage(message, previousInteractionId = null) {
  const payload = { message };
  if (previousInteractionId) {
    payload.previous_interaction_id = previousInteractionId;
  }

  const { data } = await api.post("/chat", payload);
  return data; // { reply, interaction_id }
}