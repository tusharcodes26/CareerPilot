import { useEffect, useRef, useState } from "react";
import {
    Bot,
    Send,
    Sparkles,
    UserRound,
    RotateCcw,
} from "lucide-react";

import { chatWithAgent } from "../api/careerpilot";
import ReactMarkdown from "react-markdown";

const starterMessage = {
    role: "assistant",
    content:
        "Hi! I'm your Career Copilot. I can search jobs, analyze your profile, recommend opportunities and identify skill gaps. What would you like to work on?",
};

function CareerCopilot() {
    const [messages, setMessages] = useState([
        starterMessage,
    ]);

    const [input, setInput] = useState("");
    const [loading, setLoading] = useState(false);
    const [sessionId, setSessionId] = useState(
        () => `career-${Date.now()}`
    );

    const messagesEndRef = useRef(null);

    useEffect(() => {
        messagesEndRef.current?.scrollIntoView({
            behavior: "smooth",
        });
    }, [messages, loading]);

    async function sendMessage(messageText) {
        const trimmed = messageText.trim();

        if (!trimmed || loading) return;

        const userMessage = {
            role: "user",
            content: trimmed,
        };

        setMessages((current) => [
            ...current,
            userMessage,
        ]);

        setInput("");
        setLoading(true);

        try {
            const result = await chatWithAgent(
                trimmed,
                sessionId
            );

            setMessages((current) => [
                ...current,
                {
                    role: "assistant",
                    content: result.response,
                },
            ]);
        } catch (error) {
            console.error(error);

            setMessages((current) => [
                ...current,
                {
                    role: "assistant",
                    content:
                        "I couldn't complete that request. Please try again.",
                    error: true,
                },
            ]);
        } finally {
            setLoading(false);
        }
    }

    function handleSubmit(event) {
        event.preventDefault();
        sendMessage(input);
    }

    function resetConversation() {
        setSessionId(`career-${Date.now()}`);
        setMessages([starterMessage]);
        setInput("");
    }

    const suggestions = [
        "I'm candidate 1. What jobs are best for me?",
        "Find remote AI internships using Python and LLMs.",
        "What skills am I missing for AI engineering?",
        "What does my candidate profile say about my strengths?",
    ];

    return (
        <div className="page copilot-page">
            <header className="copilot-header">
                <div>
                    <span className="eyebrow">
                        LANGGRAPH + GEMINI
                    </span>

                    <h1>Your AI career copilot.</h1>

                    <p>
                        CareerPilot can reason over your profile,
                        search jobs, retrieve recommendations and
                        remember context across the conversation.
                    </p>
                </div>

                <button
                    className="reset-chat"
                    onClick={resetConversation}
                >
                    <RotateCcw size={15} />
                    New conversation
                </button>
            </header>

            <section className="copilot-shell">
                <div className="chat-topbar">
                    <div className="agent-identity">
                        <div className="agent-avatar">
                            <Bot size={20} />
                        </div>

                        <div>
                            <strong>Career Copilot</strong>

                            <span>
                                <i />
                                Agent online
                            </span>
                        </div>
                    </div>

                    <div className="agent-stack">
                        Gemini • LangGraph • pgvector
                    </div>
                </div>

                <div className="chat-messages">
                    {messages.map((message, index) => (
                        <div
                            key={index}
                            className={
                                message.role === "user"
                                    ? "message-row user"
                                    : "message-row assistant"
                            }
                        >
                            <div className="message-avatar">
                                {message.role === "user" ? (
                                    <UserRound size={17} />
                                ) : (
                                    <Sparkles size={17} />
                                )}
                            </div>

                            <div
                                className={
                                    message.error
                                        ? "message-bubble error-message"
                                        : "message-bubble"
                                }
                            >
                                {message.role === "assistant" ? (
                                    <ReactMarkdown>
                                        {message.content}
                                    </ReactMarkdown>
                                ) : (
                                    message.content
                                )}
                            </div>
                        </div>
                    ))}

                    {loading && (
                        <div className="message-row assistant">
                            <div className="message-avatar">
                                <Sparkles size={17} />
                            </div>

                            <div className="message-bubble thinking">
                                <span />
                                <span />
                                <span />
                            </div>
                        </div>
                    )}

                    <div ref={messagesEndRef} />
                </div>

                {messages.length === 1 && (
                    <div className="chat-suggestions">
                        {suggestions.map((suggestion) => (
                            <button
                                key={suggestion}
                                onClick={() =>
                                    sendMessage(suggestion)
                                }
                            >
                                {suggestion}
                            </button>
                        ))}
                    </div>
                )}

                <form
                    className="chat-input"
                    onSubmit={handleSubmit}
                >
                    <textarea
                        rows="1"
                        value={input}
                        placeholder="Ask CareerPilot about jobs, skills or your career..."
                        onChange={(event) =>
                            setInput(event.target.value)
                        }
                        onKeyDown={(event) => {
                            if (
                                event.key === "Enter" &&
                                !event.shiftKey
                            ) {
                                event.preventDefault();
                                sendMessage(input);
                            }
                        }}
                    />

                    <button
                        type="submit"
                        disabled={
                            loading || !input.trim()
                        }
                    >
                        <Send size={17} />
                    </button>
                </form>

                <div className="chat-footer">
                    CareerPilot uses tools and retrieved data.
                    AI responses may require verification.
                </div>
            </section>
        </div>
    );
}

export default CareerCopilot;