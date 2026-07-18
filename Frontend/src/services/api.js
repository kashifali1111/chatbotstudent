import axios from "axios";

// Configurable via .env (VITE_API_URL). Falls back to localhost for local dev.
// Create a `.env` file (see `.env.example`) and set VITE_API_URL to your
// deployed backend URL when shipping to production.
const BASE_URL = import.meta.env.VITE_API_URL || "http://localhost:5000";

const API = axios.create({
  baseURL: BASE_URL,
  timeout: 15000,
});

export const sendMessage = async (message) => {
  const response = await API.post("/chat", { message });
  return response.data.response;
};
