// src/components/MessageBubble.jsx

import React from "react";

function MessageBubble({ sender, text }) {
  const isUser = sender === "user";

  // Preserve line breaks
  const formattedText = text
    .split("\n")
    .map((line, index) => (
      <div
        key={index}
        style={{
          marginBottom:
            line.trim() === "" ? "10px" : "4px",
          whiteSpace: "pre-wrap",
          fontWeight: line.startsWith("##")
            ? "700"
            : "400",
          fontSize: line.startsWith("##")
            ? "19px"
            : "17px"
        }}
      >
        {line.replace("##", "").trim()}
      </div>
    ));

  return (
    <div
      style={{
        display: "flex",
        justifyContent: isUser
          ? "flex-end"
          : "flex-start",
        marginBottom: "16px"
      }}
    >
      <div
        style={{
          maxWidth: "72%",
          padding: "14px 18px",
          borderRadius: isUser
            ? "18px 18px 4px 18px"
            : "18px 18px 18px 4px",
          background: isUser
            ? "linear-gradient(90deg,#2563eb,#7c3aed)"
            : "white",
          color: isUser ? "white" : "#0f172a",
          fontSize: "17px",
          lineHeight: "1.6",
          boxShadow:
            "0 6px 16px rgba(0,0,0,0.05)",
          border: isUser
            ? "none"
            : "1px solid #e5e7eb",
          whiteSpace: "pre-wrap"
        }}
      >
        {formattedText}
      </div>
    </div>
  );
}

export default MessageBubble;