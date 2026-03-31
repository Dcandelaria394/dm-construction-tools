// config/jobtread_config.js
// DM Construction Services — JobTread API Configuration (JavaScript)
// -------------------------------------------------------------------
// DO NOT commit real API keys. Use environment variables or .env file.

const config = {
  // ── API Credentials ────────────────────────────────────────────────
  apiUrl: "https://app.jobtread.com/api",
  apiKey: process.env.JOBTREAD_API_KEY || "YOUR_API_KEY_HERE",

  // ── Organization ───────────────────────────────────────────────────
  orgId: process.env.JOBTREAD_ORG_ID || "YOUR_ORG_ID_HERE",

  // ── Cost Type IDs ──────────────────────────────────────────────────
  costTypes: {
    materials:      "22NX5mHY9TDj",
    subcontractor:  "22NX5mHYBKhC", // also used for Labor
  },

  // ── Template Job IDs ───────────────────────────────────────────────
  templates: {
    homeRemodel: "22PU4PekCWVX",  // 214 items
    bathRemodel: "JOB_1713_ID",   // 87 items
    ballpark:    "22PU4JZzjqtn",
  },

  // ── Standard Folder Names ──────────────────────────────────────────
  standardFolders: [
    "Subcontractor Estimates & Invoices",
    "Permit Files",
    "Material Invoices",
    "Financial Records",
    "Design Documents",
    "Drawings/Plans",
  ],

  // ── Headers ────────────────────────────────────────────────────────
  getHeaders() {
    return {
      "Content-Type": "application/json",
      "Authorization": `Bearer ${this.apiKey}`,
    };
  },
};

module.exports = config;
