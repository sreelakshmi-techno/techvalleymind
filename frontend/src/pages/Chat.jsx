// src/pages/Chat.jsx

import React, { useState } from "react";
import ChatBox from "../components/ChatBox";
import logo from "../assets/logo.png";

function Chat() {
  const chatBoxRef = React.useRef();
  const [messages, setMessages] = useState([
    {
      sender: "ai",
      text: "Hello 👋 Welcome to TechValleyMind."
    }
  ]);

  const [sessionId, setSessionId] = useState(
    "user_" + Date.now()
  );

  const [loading, setLoading] = useState(false);

  const sendQuickMessage = async (text) => {
    setLoading(true);
    if (chatBoxRef.current) {
      await chatBoxRef.current.sendQuickMessage(text, sessionId);
    }
    setLoading(false);
  };

  const startNewChat = () => {
    setMessages([
      {
        sender: "ai",
        text: "Hello 👋 Welcome to TechValleyMind."
      }
    ]);

    setSessionId(
      "user_" + Date.now()
    );
  };

  return (
    <div
      style={{
        minHeight: "100vh",
        background: "#f5f7ff",
        display: "flex",
        fontFamily: '"Times New Roman", serif'
      }}
    >
      {/* Sidebar */}
      <aside
        style={{
          width: "280px",
          background: "#0f172a",
          color: "white",
          padding: "24px 18px",
          display: "flex",
          flexDirection: "column",
          justifyContent: "space-between"
        }}
      >
        <div>
          {/* Logo */}
          <div
            style={{
              display: "flex",
              alignItems: "center",
              gap: "12px",
              marginBottom: "28px"
            }}
          >
            <img
              src={logo}
              alt="logo"
              style={{
                width: "42px",
                height: "42px",
                objectFit: "contain"
              }}
            />

            <div>
              <h2
                style={{
                  margin: 0,
                  fontSize: "22px"
                }}
              >
                TechValleyMind
              </h2>

              <p
                style={{
                  margin: 0,
                  fontSize: "13px",
                  color: "#94a3b8"
                }}
              >
                AI Support Agent
              </p>
            </div>
          </div>

          {/* New Chat */}
          <div
            style={newChatButton}
            onClick={startNewChat}
          >
            + New Chat
          </div>

          {/* History */}
          <div>
            <p style={historyTitle}>Quick Actions</p>

            <div
              style={chatItem}
              onClick={() =>
                sendQuickMessage(
                  "I want admission details"
                )
              }
            >
              Admission Enquiry
            </div>

            <div
              style={chatItem}
              onClick={() =>
                sendQuickMessage(
                  "Tell me about AI courses"
                )
              }
            >
              AI Courses
            </div>

            <div
              style={chatItem}
              onClick={() =>
                sendQuickMessage(
                  "Tell me fee details"
                )
              }
            >
              Fee Details
            </div>
          </div>
        </div>

        {/* Footer */}
        <p
          style={{
            fontSize: "13px",
            color: "#94a3b8"
          }}
        >
          © Technovalley
        </p>
      </aside>

      {/* Main Chat Area */}
      <main
        style={{
          flex: 1,
          padding: "30px"
        }}
      >
        <ChatBox 
          ref={chatBoxRef} 
          messages={messages} 
          setMessages={setMessages} 
          sessionId={sessionId} 
        />
      </main>
    </div>
  );
}

const historyTitle = {
  fontSize: "14px",
  color: "#94a3b8",
  marginBottom: "12px"
};

const chatItem = {
  padding: "12px 14px",
  background: "#1e293b",
  borderRadius: "10px",
  marginBottom: "10px",
  fontSize: "15px",
  cursor: "pointer"
};

const newChatButton = {
  width: "100%",
  padding: "14px",
  borderRadius: "12px",
  border: "none",
  background:
    "linear-gradient(90deg,#2563eb,#7c3aed)",
  color: "white",
  fontSize: "16px",
  cursor: "pointer",
  marginBottom: "24px"
};

export default Chat;