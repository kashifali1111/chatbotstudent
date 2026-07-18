import { useEffect, useRef } from "react";

function ChatWindow({ messages, isTyping }) {
  const bottomRef = useRef(null);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages, isTyping]);

  return (
    <div className="chat-window">
      {messages.map((msg, index) => (
        <div
          key={index}
          className={msg.sender === "user" ? "user-message" : "bot-message"}
        >
          <strong>{msg.sender === "user" ? "👤 You" : "🤖 Student AI"}</strong>
          <p>{msg.text}</p>
        </div>
      ))}

      {isTyping && (
        <div className="bot-message typing-indicator">
          <strong>🤖 Student AI</strong>
          <p>
            <span className="dot" />
            <span className="dot" />
            <span className="dot" />
          </p>
        </div>
      )}

      <div ref={bottomRef} />
    </div>
  );
}

export default ChatWindow;
