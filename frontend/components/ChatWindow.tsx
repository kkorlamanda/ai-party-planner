"use client";

import React, { useState, useRef, useEffect } from "react";
import { Send } from "lucide-react";

interface Message {
    role: "user" | "assistant";
    content: string;
}

export default function ChatWindow({
    onSend,
    externalIsLoading = false,
    disableInput = false,
    initialMessages = [],
    onSuccess
}: {
    onSend?: (message: string) => void,
    externalIsLoading?: boolean,
    disableInput?: boolean,
    initialMessages?: Message[],
    onSuccess?: (data: any) => void
}) {
    const [messages, setMessages] = useState<Message[]>(
        initialMessages.length > 0
            ? initialMessages
            : [{ role: "assistant", content: "Hello! I'm your AI Party Planner. How can I help you today?" }]
    );
    const [input, setInput] = useState("");
    const [internalIsLoading, setInternalIsLoading] = useState(false);
    const messagesEndRef = useRef<HTMLDivElement>(null);

    // Use external loading state if provided, otherwise internal
    const isLoading = externalIsLoading || internalIsLoading;

    const scrollToBottom = () => {
        messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
    };

    useEffect(() => {
        scrollToBottom();
    }, [messages]);

    const handleSend = async () => {
        if (!input.trim()) return;

        const userMessage: Message = { role: "user", content: input };
        setMessages((prev) => [...prev, userMessage]);
        const currentInput = input;
        setInput("");

        // If custom handler provided, use it
        if (onSend) {
            onSend(currentInput);
            return;
        }

        setInternalIsLoading(true);

        try {
            const response = await fetch("http://localhost:8000/api/chat/message", {
                method: "POST",
                headers: {
                    "Content-Type": "application/json",
                },
                body: JSON.stringify({
                    content: userMessage.content,
                    session_id: "default"
                }),
            });

            if (!response.ok) {
                throw new Error("Failed to fetch response");
            }

            const data = await response.json();
            const assistantMessage: Message = {
                role: "assistant",
                content: data.content,
            };
            setMessages((prev) => [...prev, assistantMessage]);

            if (onSuccess) {
                onSuccess(data);
            }

            // Check if context has meaningful data (theme or budget)
            if (data.context && (data.context.theme || data.context.budget)) {
                // Redirect to plan page after first meaningful request
                // Only redirect if NOT already on plan page (check via window location or prop)
                if (!window.location.pathname.includes("/plan")) {
                    setTimeout(() => {
                        window.location.href = "/plan";
                    }, 1500);
                }
            }
        } catch (error) {
            console.error("Error sending message:", error);
            const errorMessage: Message = {
                role: "assistant",
                content: "Sorry, I encountered an error. Please try again.",
            };
            setMessages((prev) => [...prev, errorMessage]);
        } finally {
            setInternalIsLoading(false);
        }
    };

    return (
        <div className="flex flex-col h-[600px] w-full max-w-2xl bg-white dark:bg-zinc-900 rounded-xl shadow-lg overflow-hidden border border-gray-200 dark:border-zinc-800">
            <div className="flex-1 overflow-y-auto p-4 space-y-4">
                {messages.map((msg, index) => (
                    <div
                        key={index}
                        className={`flex ${msg.role === "user" ? "justify-end" : "justify-start"}`}
                    >
                        <div
                            className={`max-w-[80%] p-3 rounded-2xl ${msg.role === "user"
                                ? "bg-blue-600 text-white rounded-br-none"
                                : "bg-gray-100 dark:bg-zinc-800 text-gray-800 dark:text-gray-200 rounded-bl-none"
                                }`}
                        >
                            {msg.content}
                        </div>
                    </div>
                ))}
                {isLoading && (
                    <div className="flex justify-start">
                        <div className="bg-gray-100 dark:bg-zinc-800 p-3 rounded-2xl rounded-bl-none">
                            <span className="animate-pulse">Typing...</span>
                        </div>
                    </div>
                )}
                <div ref={messagesEndRef} />
            </div>
            <div className="p-4 border-t border-gray-200 dark:border-zinc-800 bg-gray-50 dark:bg-zinc-900">
                <div className="flex gap-2">
                    <input
                        type="text"
                        value={input}
                        onChange={(e) => setInput(e.target.value)}
                        onKeyPress={(e) => e.key === "Enter" && !disableInput && !isLoading && handleSend()}
                        placeholder="Describe your party idea..."
                        disabled={disableInput || isLoading}
                        className="flex-1 p-3 rounded-lg border border-gray-300 dark:border-zinc-700 bg-white dark:bg-zinc-800 focus:outline-none focus:ring-2 focus:ring-blue-500 disabled:opacity-50 disabled:cursor-not-allowed"
                    />
                    <button
                        onClick={handleSend}
                        disabled={disableInput || isLoading}
                        className="p-3 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition-colors disabled:opacity-50 disabled:cursor-not-allowed"
                    >
                        <Send size={20} />
                    </button>
                </div>
            </div>
        </div>
    );
}
