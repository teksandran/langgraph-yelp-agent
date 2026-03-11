import React, { useMemo, useState } from "react";
import SearchForm from "./components/SearchForm";
import ChatWindow from "./components/ChatWindow";

export default function App() {
  const [messages, setMessages] = useState([
    {
      role: "assistant",
      text: "Hi. Ask me for local recommendations like 'best sushi in Irvine' or 'coffee near Seattle'.",
      businesses: []
    }
  ]);

  const threadId = useMemo(() => crypto.randomUUID(), []);

  async function handleSend(message) {
    const userMessage = { role: "user", text: message, businesses: [] };
    setMessages((prev) => [...prev, userMessage]);

    try {
      const response = await fetch("http://127.0.0.1:8000/api/chat", {
        method: "POST",
        headers: {
          "Content-Type": "application/json"
        },
        body: JSON.stringify({
          message,
          thread_id: threadId
        })
      });

      if (!response.ok) {
        throw new Error(`Request failed: ${response.status}`);
      }

      const data = await response.json();

      setMessages((prev) => [
        ...prev,
        {
          role: "assistant",
          text: data.answer,
          businesses: data.businesses || []
        }
      ]);
    } catch (error) {
      setMessages((prev) => [
        ...prev,
        {
          role: "assistant",
          text: `Error: ${error.message}`,
          businesses: []
        }
      ]);
    }
  }

  return (
    <div className="page">
      <div className="container">
        <h1>LangGraph Yelp Chatbot</h1>
        <p className="subtitle">
          Ask for restaurants, cafes, bars, salons, and more.
        </p>

        <SearchForm onSend={handleSend} />
        <ChatWindow messages={messages} />
      </div>
    </div>
  );
}