// src/components/TypingLoader.jsx

import React from "react";

function TypingLoader() {
  return (
    <div
      style={{
        display: "flex",
        justifyContent: "flex-start",
        marginBottom: "16px"
      }}
    >
      <div
        style={{
          background: "white",
          border: "1px solid #e5e7eb",
          borderRadius: "18px 18px 18px 4px",
          padding: "14px 18px",
          minWidth: "70px",
          boxShadow:
            "0 6px 16px rgba(0,0,0,0.05)"
        }}
      >
        <div
          style={{
            display: "flex",
            gap: "6px",
            alignItems: "center"
          }}
        >
          <span style={dot}></span>
          <span style={dot}></span>
          <span style={dot}></span>
        </div>
      </div>
    </div>
  );
}

const dot = {
  width: "8px",
  height: "8px",
  borderRadius: "50%",
  background: "#64748b",
  display: "inline-block"
};

export default TypingLoader;