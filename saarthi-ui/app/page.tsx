"use client";

import { useState, useRef, useEffect } from "react";
import { motion, AnimatePresence } from "framer-motion";
import { Sparkles, Send, Feather } from "lucide-react";
import VerseCard from "./components/VerseCard";
import TypingIndicator from "./components/TypingIndicator";

interface Message {
  id: string;
  role: "user" | "assistant";
  content: string;
  source?: string;
  verse?: string;
}

export default function Home() {
  const [messages, setMessages] = useState<Message[]>([]);
  const [input, setInput] = useState("");
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const messagesEndRef = useRef<HTMLDivElement>(null);
  const inputRef = useRef<HTMLInputElement>(null);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages, isLoading]);

  const handleSendMessage = async () => {
    if (!input.trim() || isLoading) return;

    const userMessage: Message = {
      id: Date.now().toString(),
      role: "user",
      content: input.trim(),
    };

    setMessages((prev) => [...prev, userMessage]);
    setInput("");
    setIsLoading(true);
    setError(null);

    try {
      const response = await fetch("http://localhost:8000/chat", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({ user_message: userMessage.content }),
      });

      if (!response.ok) {
        const errorData = await response.json().catch(() => ({}));
        const errorMessage = errorData.detail || errorData.message || `Server error (${response.status})`;
        throw new Error(errorMessage);
      }

      const data = await response.json();
      
      if (!data.reply) {
        throw new Error("Empty response from server");
      }

      const assistantMessage: Message = {
        id: (Date.now() + 1).toString(),
        role: "assistant",
        content: data.reply || "",
        source: data.source,
        verse: data.verse || data.source,
      };

      setMessages((prev) => [...prev, assistantMessage]);
      setError(null);
    } catch (err) {
      const errorMessage = err instanceof Error ? err.message : "Unknown error";
      console.error("Chat error:", err);
      
      // Show user-friendly error messages
      if (errorMessage.includes("Failed to fetch") || errorMessage.includes("NetworkError")) {
        setError("Cannot connect to Saarthi. Please ensure the backend server is running on http://localhost:8000");
      } else if (errorMessage.includes("504") || errorMessage.includes("timed out") || errorMessage.includes("timeout")) {
        setError("Response is taking too long. Please try a shorter question or check if Ollama is running properly.");
      } else if (errorMessage.includes("500")) {
        setError("Saarthi encountered an error. Please check if Ollama is running with the qwen3:4b model.");
      } else {
        setError(`Saarthi is currently meditating... ${errorMessage}`);
      }
    } finally {
      setIsLoading(false);
    }
  };

  const handleQuickAction = (action: string) => {
    setInput(action);
    inputRef.current?.focus();
  };

  const handleKeyDown = (e: React.KeyboardEvent<HTMLInputElement>) => {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      handleSendMessage();
    }
  };

  return (
    <div className="flex flex-col h-screen bg-[#FAF9F6] overflow-hidden">
      {/* Sticky Header */}
      <header className="sticky top-0 z-50 bg-[#FAF9F6] border-b-2 border-[#D4AF37] shadow-sm">
        <div className="max-w-4xl mx-auto px-4 py-4 flex items-center gap-3">
          <Sparkles className="w-6 h-6 text-[#FF9933]" />
          <h1 className="text-3xl font-serif font-semibold text-gray-800" style={{ fontFamily: 'var(--font-playfair), serif' }}>
            Saarthi
          </h1>
        </div>
      </header>

      {/* Messages Container */}
      <div className="flex-1 overflow-y-auto px-4 py-6">
        <div className="max-w-4xl mx-auto space-y-6">
          {messages.length === 0 && !isLoading && (
            <motion.div
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ duration: 0.5 }}
              className="flex flex-col items-center justify-center min-h-[60vh] text-center"
            >
              <motion.div
                initial={{ scale: 0.8, opacity: 0 }}
                animate={{ scale: 1, opacity: 1 }}
                transition={{ delay: 0.2, duration: 0.5 }}
                className="mb-6"
              >
                <Feather className="w-20 h-20 text-[#D4AF37]" strokeWidth={1.5} />
              </motion.div>
              <h2 className="text-2xl font-serif font-medium text-gray-800 mb-8" style={{ fontFamily: 'var(--font-playfair), serif' }}>
                Welcome, Arjuna. What seeks your heart today?
              </h2>
              <div className="flex flex-wrap gap-3 justify-center">
                {["Find Inner Peace", "Overcoming Fear", "Work-Life Balance"].map((action) => (
                  <motion.button
                    key={action}
                    whileHover={{ scale: 1.05 }}
                    whileTap={{ scale: 0.95 }}
                    onClick={() => handleQuickAction(action)}
                    className="px-5 py-2.5 rounded-full bg-white border border-[#D4AF37]/30 text-gray-700 hover:bg-[#D4AF37]/10 hover:border-[#D4AF37]/50 transition-colors text-sm font-medium shadow-sm"
                  >
                    {action}
                  </motion.button>
                ))}
              </div>
            </motion.div>
          )}

          <AnimatePresence>
            {messages.map((message) => (
              <motion.div
                key={message.id}
                initial={{ opacity: 0, y: 20 }}
                animate={{ opacity: 1, y: 0 }}
                exit={{ opacity: 0, y: -10 }}
                transition={{ duration: 0.3 }}
                className={`flex ${message.role === "user" ? "justify-end" : "justify-start"}`}
              >
                <div className={`max-w-[80%] ${message.role === "user" ? "order-2" : "order-1"}`}>
                  {message.role === "assistant" && (message.verse || message.source) && (
                    <VerseCard verse={message.verse || message.source || ""} />
                  )}
                  <div
                    className={`rounded-2xl px-5 py-3 shadow-sm ${
                      message.role === "user"
                        ? "bg-[#FF9933] text-white"
                        : "bg-white text-gray-800 border-l-4 border-[#D4AF37]"
                    }`}
                  >
                    <p className="text-sm leading-relaxed whitespace-pre-wrap">
                      {message.content}
                    </p>
                  </div>
                </div>
              </motion.div>
            ))}
          </AnimatePresence>

          {isLoading && (
            <motion.div
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              className="flex justify-start"
            >
              <div className="bg-white rounded-2xl border-l-4 border-[#D4AF37] shadow-sm">
                <TypingIndicator />
              </div>
            </motion.div>
          )}

          {error && (
            <motion.div
              initial={{ opacity: 0, y: 10 }}
              animate={{ opacity: 1, y: 0 }}
              className="flex justify-center"
            >
              <div className="bg-white rounded-2xl px-5 py-3 border-l-4 border-red-300 shadow-sm">
                <p className="text-sm text-gray-600 italic">{error}</p>
              </div>
            </motion.div>
          )}

          <div ref={messagesEndRef} />
        </div>
      </div>

      {/* Input Bar */}
      <div className="sticky bottom-0 bg-[#FAF9F6]/80 backdrop-blur-md border-t border-[#D4AF37]/20 py-4">
        <div className="max-w-4xl mx-auto px-4">
          <div className="flex items-center gap-3 bg-white/90 backdrop-blur-sm rounded-full px-4 py-3 shadow-lg border border-[#D4AF37]/20">
            <input
              ref={inputRef}
              type="text"
              value={input}
              onChange={(e) => setInput(e.target.value)}
              onKeyDown={handleKeyDown}
              placeholder="Ask Saarthi..."
              disabled={isLoading}
              className="flex-1 bg-transparent outline-none text-gray-800 placeholder-gray-400 text-sm"
            />
            <motion.button
              whileHover={{ scale: 1.1 }}
              whileTap={{ scale: 0.95 }}
              onClick={handleSendMessage}
              disabled={isLoading || !input.trim()}
              className={`p-2 rounded-full transition-colors ${
                isLoading || !input.trim()
                  ? "bg-gray-200 text-gray-400 cursor-not-allowed"
                  : "bg-[#FF9933] text-white hover:bg-[#FF9933]/90"
              }`}
            >
              <Send className="w-5 h-5" />
            </motion.button>
          </div>
        </div>
      </div>
    </div>
  );
}
