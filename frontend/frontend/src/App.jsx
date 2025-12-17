// import { useState } from "react";

// export default function App() {
//   const [messages, setMessages] = useState([]);
//   const [input, setInput] = useState("");

//   async function send() {
//     if (!input.trim()) return;

//     setMessages([...messages, { user: input }]);
//     const messageToSend = input;
//     setInput("");

//     try {
//       const res = await fetch("http://127.0.0.1:8000/chat", {
//         method: "POST",
//         headers: { "Content-Type": "application/json" },
//         body: JSON.stringify({ message: messageToSend, session_id: "demo123" }),
//       });

//       const data = await res.json();
//       setMessages(prev => [...prev, { bot: data.reply }]);
//     } catch (err) {
//       setMessages(prev => [...prev, { bot: "⚠️ Backend error or CORS issue" }]);
//       console.error(err);
//     }
//   }

//   return (
//     <div style={{ maxWidth: 500, margin: "50px auto", fontFamily: "Arial" }}>
//       <h1>🤖 AI Loan Assistant</h1>
//       <div style={{ minHeight: 300, border: "1px solid #ccc", padding: 10, marginBottom: 10 }}>
//         {messages.map((m, i) => (
//           <div key={i} style={{ margin: 5 }}>
//             {m.user && <div style={{ textAlign: "right" }}>You: {m.user}</div>}
//             {m.bot && <div>Bot: {m.bot}</div>}
//           </div>
//         ))}
//       </div>
//       <input
//         style={{ width: "80%", padding: 8 }}
//         value={input}
//         onChange={(e) => setInput(e.target.value)}
//       />
//       <button style={{ padding: 8, marginLeft: 5 }} onClick={send}>
//         Send
//       </button>
//     </div>
//   );
// }

import { useState, useEffect } from "react";

export default function App() {
  const [messages, setMessages] = useState([]);
  const [input, setInput] = useState("");

  // On first load, get the initial greeting from backend
  useEffect(() => {
    async function startConversation() {
      const res = await fetch("http://127.0.0.1:8000/chat", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ message: "", session_id: "demo123" })
      });
      const data = await res.json();
      setMessages([{ bot: data.reply }]);
    }
    startConversation();
  }, []);

  async function send() {
    if (!input.trim()) return; // Don't send empty messages

    const userMessage = input;
    setMessages((prev) => [...prev, { user: userMessage }]);
    setInput("");

    const res = await fetch("http://127.0.0.1:8000/chat", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ message: userMessage, session_id: "demo123" })
    });

    const data = await res.json();
    setMessages((prev) => [...prev, { bot: data.reply }]);
  }

  return (
    <div className="p-6 max-w-xl mx-auto bg-blue-50 rounded-lg shadow-md h-screen flex flex-col">
      <h1 className="text-2xl font-bold mb-4">AI Loan Assistant</h1>

      <div className="flex-1 overflow-auto mb-4">
        {messages.map((m, i) => (
          <div key={i} className="mb-2">
            {m.user && <p className="text-right"><b>You:</b> {m.user}</p>}
            {m.bot && <p className="text-left bg-white p-2 rounded shadow"><b>Bot:</b> {m.bot}</p>}
          </div>
        ))}
      </div>

      <div className="flex">
        <input
          className="flex-1 p-2 border rounded"
          value={input}
          onChange={(e) => setInput(e.target.value)}
          placeholder="Type your message…"
          onKeyDown={(e) => e.key === "Enter" && send()}
        />
        <button
          className="ml-2 px-4 bg-blue-600 text-white rounded"
          onClick={send}
        >
          Send
        </button>
      </div>
    </div>
  );
}

