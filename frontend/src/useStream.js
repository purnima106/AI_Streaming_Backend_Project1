import { useState, useRef, useCallback } from "react";

const BASE_URL = "http://localhost:8000";

export function useStream() {

    const [messages, setMessages] = useState([]);
    const [streaming, setStreaming] = useState(false);
    const [currentResponse, setCurrentResponse] = useState("");

    const sessionIdRef = useRef(null);
    const eventSourceRef = useRef(null);

    const send = useCallback(async (message, systemPrompt = "default") => {

        if (streaming) return;

        // Show user message immediately
        setMessages(prev => [
            ...prev,
            {
                role: "user",
                content: message
            }
        ]);

        setStreaming(true);
        setCurrentResponse("");

        // Create / Resume session
        const response = await fetch(`${BASE_URL}/chat`, {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                message,
                session_id: sessionIdRef.current,
                system_prompt_key: systemPrompt
            })
        });

        const data = await response.json();

        sessionIdRef.current = data.session_id;

        let assistantMessage = "";

        const eventSource = new EventSource(
            `${BASE_URL}/stream/${data.session_id}`
        );

        eventSourceRef.current = eventSource;

        eventSource.onmessage = (event) => {

            const token = event.data.replace(/\\n/g, "\n");

            assistantMessage += token;

            setCurrentResponse(assistantMessage);

        };

        eventSource.addEventListener("done", () => {

            eventSource.close();

            setMessages(prev => [
                ...prev,
                {
                    role: "assistant",
                    content: assistantMessage
                }
            ]);

            setCurrentResponse("");

            setStreaming(false);

        });

        eventSource.addEventListener("error", () => {

            eventSource.close();

            setStreaming(false);

        });

    }, [streaming]);

    const cancel = useCallback(async () => {

        eventSourceRef.current?.close();

        if (sessionIdRef.current) {

            await fetch(
                `${BASE_URL}/cancel/${sessionIdRef.current}`,
                {
                    method: "DELETE"
                }
            );

        }

        setStreaming(false);

    }, []);

    const reset = useCallback(async () => {

        eventSourceRef.current?.close();

        if (sessionIdRef.current) {

            await fetch(
                `${BASE_URL}/session/${sessionIdRef.current}`,
                {
                    method: "DELETE"
                }
            );

            sessionIdRef.current = null;

        }

        setMessages([]);

        setCurrentResponse("");

        setStreaming(false);

    }, []);

    return {
        messages,
        streaming,
        currentResponse,
        send,
        cancel,
        reset
    };

}