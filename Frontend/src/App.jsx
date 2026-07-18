import { useState } from "react";
import Sidebar from "./components/Sidebar";
import Header from "./components/Header";
import ChatWindow from "./components/Chatwindow";
import InputBox from "./components/Inputbox";
import "./App.css";
import { sendMessage } from "./services/api";

const WELCOME_MESSAGE = {
  sender: "bot",
  text: "Hi! I'm Student AI 👋 Ask me about admissions, fees, hostel, library, exams, placements, scholarships, and more.",
};

function App() {
  const [messages, setMessages] = useState([WELCOME_MESSAGE]);
  const [isTyping, setIsTyping] = useState(false);

  const handleSend = async (message) => {
    if (!message.trim()) return;

    const userMessage = { sender: "user", text: message };
    setMessages((prev) => [...prev, userMessage]);
    setIsTyping(true);

    try {
      const reply = await sendMessage(message);

      const botMessage = {
        sender: "bot",
        text: reply.answer,
      };

      setMessages((prev) => [...prev, botMessage]);
    } catch (error) {
      console.error(error);

      setMessages((prev) => [
        ...prev,
        {
          sender: "bot",
          text: "❌ Unable to connect to the chatbot server. Please make sure the backend is running and try again.",
        },
      ]);
    } finally {
      setIsTyping(false);
    }
  };

  return (
    <div className="app">
      <Sidebar onQuickAsk={handleSend} />

      <div className="main">
        <Header />

        <ChatWindow messages={messages} isTyping={isTyping} />

        <InputBox onSend={handleSend} disabled={isTyping} />
      </div>
    </div>
  );
}

export default App;
