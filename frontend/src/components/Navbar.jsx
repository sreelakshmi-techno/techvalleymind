import React from "react";
import logo from "../assets/logo.png";

function Navbar() {
  return (
    <div
      style={{
        padding: "20px 40px",
        display: "flex",
        alignItems: "center",
        gap: "12px",
        borderBottom: "1px solid #1e293b"
      }}
    >
      <img
        src={logo}
        alt="Logo"
        style={{
          width: "50px",
          height: "50px",
          objectFit: "contain"
        }}
      />

      <h2
        style={{
          color: "white",
          margin: 0
        }}
      >
        TechValleyMind
      </h2>
    </div>
  );
}

export default Navbar;