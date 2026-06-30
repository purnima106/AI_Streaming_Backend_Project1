import { useState } from "react";
import { useStream } from "./useStream";

const SYSTEM_PROMPTS = [
  { key: "default", label: "Default" },
  { key: "concise", label: "Concise" },
  { key: "socratic", label: "Socratic" },
];

export default function App() {
  const {
    messages,
    streaming,
    currentResponse,
    send,
    cancel,
    reset,
  } = useStream();

  const [input, setInput] = useState("");
  const [promptKey, setPromptKey] = useState("default");

  const handleSend = () => {
    if (!input.trim() || streaming) return;

    send(input.trim(), promptKey);

    setInput("");
  };

  return (
    <div
      style={{
        maxWidth: "900px",
        margin: "30px auto",
        padding: "20px",
        fontFamily: "Arial",
      }}
    >
      <h2>Streaming AI Chat</h2>

      <div
        style={{
          display: "flex",
          justifyContent: "space-between",
          marginBottom: "20px",
        }}
      >
        <select
          value={promptKey}
          onChange={(e) => setPromptKey(e.target.value)}
        >
          {SYSTEM_PROMPTS.map((prompt) => (
            <option key={prompt.key} value={prompt.key}>
              {prompt.label}
            </option>
          ))}
        </select>

        <button onClick={reset}>New Chat</button>
      </div>

      <div
        style={{
          border: "1px solid #ccc",
          borderRadius: "10px",
          minHeight: "450px",
          padding: "15px",
          overflowY: "auto",
          marginBottom: "20px",
        }}
      >
        {messages.map((message, index) => (
          <div
            key={index}
            style={{
              marginBottom: "15px",
            }}
          >
            <strong>
              {message.role === "user" ? "You" : "Assistant"}
            </strong>

            <div
              style={{
                background:
                  message.role === "user"
                    ? "#d9ecff"
                    : "#f4f4f4",
                padding: "10px",
                borderRadius: "8px",
                marginTop: "5px",
                whiteSpace: "pre-wrap",
              }}
            >
              {message.content}
            </div>
          </div>
        ))}

        {streaming && (
          <div>
            <strong>Assistant</strong>

            <div
              style={{
                background: "#f4f4f4",
                padding: "10px",
                borderRadius: "8px",
                marginTop: "5px",
                whiteSpace: "pre-wrap",
              }}
            >
              {currentResponse}
              <span>▋</span>
            </div>
          </div>
        )}
      </div>

      <textarea
        rows={3}
        value={input}
        placeholder="Ask something..."
        onChange={(e) => setInput(e.target.value)}
        onKeyDown={(e) => {
          if (e.key === "Enter" && !e.shiftKey) {
            e.preventDefault();
            handleSend();
          }
        }}
        style={{
          width: "100%",
          padding: "10px",
          resize: "none",
        }}
      />

      <div
        style={{
          marginTop: "15px",
        }}
      >
        {streaming ? (
          <button onClick={cancel}>Stop</button>
        ) : (
          <button onClick={handleSend}>Send</button>
        )}
      </div>
    </div>
  );
}