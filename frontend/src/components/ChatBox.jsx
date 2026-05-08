// src/components/ChatBox.jsx

import React, { useState, useEffect, useRef, forwardRef, useImperativeHandle } from "react";
import axios from "axios";
import MessageBubble from "./MessageBubble";
import TypingLoader from "./TypingLoader";

const ChatBox = forwardRef(({ messages, setMessages, sessionId }, ref) => {
  const [input, setInput] = useState("");
  const [typing, setTyping] = useState(false);
  const [loading, setLoading] = useState(false);
  const messagesEndRef = useRef(null);

  // ==========================================
  // AUTO SCROLL TO BOTTOM
  // ==========================================
  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({
      behavior: "smooth"
    });
  }, [messages]);

  // Expose sendQuickMessage to parent component
  useImperativeHandle(ref, () => ({
    sendQuickMessage: async (text, sessionId) => {
      const userMessage = {
        sender: "user",
        text: text
      };

      setMessages((prev) => [...prev, userMessage]);

      try {
        setLoading(true);
        setTyping(true);
        const res = await axios.post(
          "http://127.0.0.1:8000/api/chat",
          {
            message: text,
            session_id: sessionId
          }
        );

        const botMessage = {
          sender: "ai",
          text: res.data.ai_response || res.data.reply || "Thank you for your message."
        };

        setMessages((prev) => [
          ...prev,
          botMessage
        ]);
      } catch (error) {
        setMessages((prev) => [
          ...prev,
          {
            sender: "ai",
            text: "⚠ Unable to connect to server."
          }
        ]);
      }
      setLoading(false);
      setTyping(false);
    }
  }));

  // ==========================================
  // SEND MESSAGE TO BACKEND
  // ==========================================
  const sendMessage = async () => {
    if (!input.trim()) return;

    const userText = input.trim();

    // Show user message instantly
    setMessages((prev) => [
      ...prev,
      {
        sender: "user",
        text: userText
      }
    ]);

    setInput("");
    setLoading(true);
    setTyping(true);

    try {
      const response = await axios.post(
        "http://127.0.0.1:8000/api/chat",
        {
          session_id: sessionId,
          message: userText
        }
      );

      const aiReply =
        response.data.ai_response ||
        response.data.reply ||
        "Thank you for your message.";

      setMessages((prev) => [
        ...prev,
        {
          sender: "ai",
          text: aiReply
        }
      ]);
    } catch (error) {
      setMessages((prev) => [
        ...prev,
        {
          sender: "ai",
          text:
            "⚠ Unable to connect to server. Please try again."
        }
      ]);
    }

    setLoading(false);
    setTyping(false);
  };

  return (
    <div
      style={{
        height: "calc(100vh - 60px)",
        background: "white",
        borderRadius: "22px",
        boxShadow: "0 14px 35px rgba(0,0,0,0.05)",
        display: "flex",
        flexDirection: "column",
        overflow: "hidden"
      }}
    >
      {/* Header */}
      <div
        style={{
          padding: "20px 24px",
          borderBottom: "1px solid #e5e7eb",
          fontSize: "24px",
          fontWeight: "700",
          color: "#0f172a"
        }}
      >
        TechValleyMind Assistant
      </div>

      {/* Messages */}
      <div
        style={{
          flex: 1,
          padding: "24px",
          overflowY: "auto",
          background: "#f8fafc"
        }}
      >
        {messages.map((msg, index) => (
          <MessageBubble
            key={index}
            sender={msg.sender}
            text={msg.text}
          />
        ))}

        {loading && (
          <div style={typingStyle}>
            Tessa is typing...
          </div>
        )}

        <div ref={messagesEndRef} />
      </div>

      {/* Input */}
      <div
        style={{
          padding: "18px",
          borderTop: "1px solid #e5e7eb",
          display: "flex",
          gap: "14px",
          background: "white"
        }}
      >
        <input
          type="text"
          placeholder="Type your message..."
          value={input}
          disabled={loading}
          onChange={(e) =>
            setInput(e.target.value)
          }
          onKeyDown={(e) =>
            e.key === "Enter" && sendMessage()
          }
          style={{
            flex: 1,
            padding: "15px 18px",
            borderRadius: "14px",
            border: "1px solid #d1d5db",
            fontSize: "17px",
            outline: "none"
          }}
        />

        <button
          onClick={sendMessage}
          disabled={loading}
          style={{
            background:
              "linear-gradient(90deg,#2563eb,#7c3aed)",
            color: "white",
            border: "none",
            padding: "0 28px",
            borderRadius: "14px",
            fontSize: "16px",
            cursor: "pointer",
            fontWeight: "600"
          }}
        >
          Send
        </button>
      </div>
    </div>
  );
});

const typingStyle = {
  padding: "10px 14px",
  background: "#e2e8f0",
  borderRadius: "12px",
  width: "fit-content",
  marginTop: "10px",
  color: "#334155",
  fontStyle: "italic"
};

export default ChatBox;
