// src/pages/Home.jsx

import React from "react";
import { useNavigate } from "react-router-dom";
import logo from "../assets/logo.png";
import robot from "../assets/robot.png";

function Home() {
  const navigate = useNavigate();

  const openChat = () => {
    navigate("/chat");
  };

  return (
    <div
      style={{
        background: "#f5f7ff",
        minHeight: "100vh",
        fontFamily: '"Times New Roman", serif'
      }}
    >
      {/* Navbar */}
      <header
        style={{
          width: "90%",
          maxWidth: "1450px",
          margin: "0 auto",
          padding: "22px 0",
          display: "flex",
          justifyContent: "space-between",
          alignItems: "center"
        }}
      >
        {/* Logo Section */}
        <div
          style={{
            display: "flex",
            alignItems: "center",
            gap: "12px"
          }}
        >
          <img
            src={logo}
            alt="logo"
            style={{
              width: "50px",
              height: "50px",
              objectFit: "contain"
            }}
          />

          <div>
            <h2
              style={{
                margin: 0,
                fontSize: "28px",
                fontWeight: "700",
                color: "#0f172a",
                lineHeight: "1.2"
              }}
            >
              Technovalley Software India Pvt Ltd
            </h2>

            <p
              style={{
                margin: 0,
                fontSize: "16px",
                color: "#64748b"
              }}
            >
              A Valley of Knowledge
            </p>
          </div>
        </div>

        {/* Navigation */}
        <nav
          style={{
            display: "flex",
            gap: "28px",
            alignItems: "center"
          }}
        >
          <a href="#" style={activeLink}>Home</a>
          <a href="#" style={link}>About Us</a>
          <a href="#" style={link}>Features</a>
          <a href="#" style={link}>Solutions</a>
          <a href="#" style={link}>Contact</a>

          <button style={primaryBtn} onClick={openChat}>
            Talk to Our Agent
          </button>
        </nav>
      </header>

      {/* Hero Section */}
      <section
        style={{
          width: "90%",
          maxWidth: "1450px",
          margin: "0 auto",
          paddingTop: "20px",
          display: "grid",
          gridTemplateColumns: "1.1fr 0.9fr",
          gap: "30px",
          alignItems: "center"
        }}
      >
        {/* Left Side */}
        <div>
          <h1
            style={{
              fontSize: "82px",
              lineHeight: "1.05",
              fontWeight: "700",
              marginBottom: "18px",
              color: "#08112f"
            }}
          >
            TechValley
            <span
              style={{
                background:
                  "linear-gradient(90deg,#2563eb,#7c3aed)",
                WebkitBackgroundClip: "text",
                WebkitTextFillColor: "transparent"
              }}
            >
              Mind
            </span>
          </h1>

          <p
            style={{
              fontSize: "28px",
              color: "#475569",
              fontWeight: "600",
              marginBottom: "30px"
            }}
          >
            The Smart Face of Technovalley.
          </p>

          <div
            style={{
              display: "flex",
              gap: "16px"
            }}
          >
            <button style={primaryBtn} onClick={openChat}>
              Talk to Our Agent
            </button>

            <button style={secondaryBtn}>
              Learn More →
            </button>
          </div>
        </div>

        {/* Right Side */}
        <div style={{ textAlign: "center" }}>
          <img
            src={robot}
            alt="robot"
            style={{
              width: "100%",
              maxWidth: "470px"
            }}
          />
        </div>
      </section>

      {/* Bottom Features */}
      <section
        style={{
          width: "90%",
          maxWidth: "1450px",
          margin: "140px auto 60px auto",
          background: "white",
          borderRadius: "22px",
          padding: "18px 22px",
          display: "grid",
          gridTemplateColumns: "1fr 1fr 1fr",
          gap: "18px",
          boxShadow: "0 10px 28px rgba(0,0,0,0.04)"
        }}
      >
        <Feature
          icon="💬"
          title="Instant Responses"
          text="Get accurate answers instantly."
        />

        <Feature
          icon="🎧"
          title="Human-like Support"
          text="Professional help like a real employee."
        />

        <Feature
          icon="✨"
          title="Perfect Assistance"
          text="Smart guidance for every user."
        />
      </section>
    </div>
  );
}

/* Feature Card */
function Feature({ icon, title, text }) {
  return (
    <div
      style={{
        display: "flex",
        gap: "14px",
        alignItems: "center"
      }}
    >
      <div
        style={{
          width: "48px",
          height: "48px",
          borderRadius: "50%",
          background: "#eef2ff",
          display: "flex",
          justifyContent: "center",
          alignItems: "center",
          fontSize: "20px"
        }}
      >
        {icon}
      </div>

      <div>
        <h3
          style={{
            margin: 0,
            fontSize: "22px",
            color: "#0f172a"
          }}
        >
          {title}
        </h3>

        <p
          style={{
            margin: 0,
            fontSize: "15px",
            color: "#64748b"
          }}
        >
          {text}
        </p>
      </div>
    </div>
  );
}

/* Styles */
const link = {
  textDecoration: "none",
  color: "#0f172a",
  fontSize: "18px"
};

const activeLink = {
  ...link,
  color: "#2563eb",
  borderBottom: "2px solid #2563eb",
  paddingBottom: "4px"
};

const primaryBtn = {
  background: "linear-gradient(90deg,#2563eb,#7c3aed)",
  color: "white",
  border: "none",
  padding: "14px 24px",
  borderRadius: "14px",
  fontSize: "18px",
  cursor: "pointer"
};

const secondaryBtn = {
  background: "white",
  color: "#0f172a",
  border: "1px solid #dbe2ea",
  padding: "14px 24px",
  borderRadius: "14px",
  fontSize: "18px",
  cursor: "pointer"
};

export default Home;