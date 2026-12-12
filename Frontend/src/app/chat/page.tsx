"use client";

import { FormEvent, useEffect, useRef, useState } from "react";
import { useRouter } from "next/navigation";
import { Bot, FileText, Send, Sparkles, User as UserIcon } from "lucide-react";
import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";
import Navbar from "@/components/Navbar";
import { apiFetch } from "@/lib/api";
import { getToken, getUser } from "@/lib/auth";

interface ChatMessage {
  role: "user" | "assistant";
  content: string;
}

interface ChatResponse {
  reply?: string;
  response?: string;
  answer?: string;
  content?: string;
  message?: string;
  conversation_id?: string;
}

interface IngestResponse {
  source_doc: string;
  chunks_stored: number;
}

const QUICK_PROMPTS = [
  "Which medicines will stock out within the next 15 days?",
  "Show expiring batches and slow movers with capital at risk in BDT.",
  "Detect any supplier price hikes across current batches.",
  "What is our SOP policy for near-expiry returns and reorder buffers?",
];

export default function ChatPage() {
  const router = useRouter();
  const [messages, setMessages] = useState<ChatMessage[]>([
    {
      role: "assistant",
      content:
        "Hello! I'm the PharmaHelp AI Copilot. Ask me about stockout predictions, expiring capital at risk, supplier price hikes, purchase requests, or pharmacy SOPs.",
    },
  ]);
  const [input, setInput] = useState("");
  const [sending, setSending] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [isAdmin, setIsAdmin] = useState(false);

  // Admin Knowledge Ingest state
  const [showIngest, setShowIngest] = useState(false);
  const [sourceDoc, setSourceDoc] = useState("");
  const [docContent, setDocContent] = useState("");
  const [ingesting, setIngesting] = useState(false);
  const [ingestNotice, setIngestNotice] = useState<string | null>(null);

  const bottomRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    if (!getToken()) {
      router.replace("/login");
      return;
    }
    setIsAdmin(getUser()?.role === "admin");
  }, [router]);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages, sending]);

  async function sendMessage(text: string) {
    const trimmed = text.trim();
    if (!trimmed || sending) return;

    const userMessage: ChatMessage = { role: "user", content: trimmed };
    const conversationHistory = [...messages.slice(1), userMessage];

    setError(null);
    setInput("");
    setMessages((prev) => [...prev, userMessage]);
    setSending(true);

    try {
      const data = await apiFetch<ChatResponse>("/chat", {
        method: "POST",
        body: JSON.stringify({ messages: conversationHistory }),
      });
      const replyText =
        data.reply ||
        data.response ||
        data.answer ||
        data.content ||
        data.message ||
        JSON.stringify(data, null, 2);

      setMessages((prev) => [
        ...prev,
        { role: "assistant", content: replyText },
      ]);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Chat request failed");
    } finally {
      setSending(false);
    }
  }

  function handleSubmit(e: FormEvent) {
    e.preventDefault();
    sendMessage(input);
  }

  async function handleIngest(e: FormEvent) {
    e.preventDefault();
    setIngesting(true);
    setIngestNotice(null);
    setError(null);

    try {
      const res = await apiFetch<IngestResponse>("/knowledge/ingest", {
        method: "POST",
        body: JSON.stringify({
          source_doc: sourceDoc.trim(),
          content: docContent.trim(),
        }),
      });
      setIngestNotice(
        `Ingested "${res.source_doc}" (${res.chunks_stored} chunks stored).`
      );
      setSourceDoc("");
      setDocContent("");
    } catch (err) {
      setError(err instanceof Error ? err.message : "Knowledge ingest failed");
    } finally {
      setIngesting(false);
    }
  }

  return (
    <div className="flex min-h-screen flex-col bg-slate-50">
      <Navbar />

      <main className="mx-auto flex w-full max-w-5xl flex-1 flex-col px-4 py-6 sm:px-6">
        <div className="mb-4 flex flex-wrap items-center justify-between gap-3">
          <div>
            <h1 className="text-2xl font-bold text-slate-900">
              PharmaHelp AI Copilot
            </h1>
            <p className="text-sm text-slate-600">
              Live database tools + RAG policy assistant
            </p>
          </div>
          {isAdmin && (
            <button
              onClick={() => setShowIngest((v) => !v)}
              className="flex items-center gap-1.5 rounded-lg border border-slate-300 bg-white px-3 py-1.5 text-xs font-semibold text-slate-700 hover:bg-slate-50"
            >
              <FileText className="h-4 w-4 text-emerald-600" />
              {showIngest ? "Hide Policy Ingest" : "Ingest Policy (Admin)"}
            </button>
          )}
        </div>

        {/* Admin Knowledge Ingest Drawer */}
        {isAdmin && showIngest && (
          <form
            onSubmit={handleIngest}
            className="mb-4 rounded-xl border border-emerald-200 bg-white p-4 shadow-sm"
          >
            <h2 className="mb-2 text-sm font-bold text-slate-900">
              Add SOP / Policy Document to RAG Knowledge Base
            </h2>
            <div className="space-y-3">
              <input
                required
                value={sourceDoc}
                onChange={(e) => setSourceDoc(e.target.value)}
                placeholder="Document name (e.g. cold_chain_sop.md)"
                className="w-full rounded-lg border border-slate-300 px-3 py-1.5 text-sm focus:border-emerald-500 focus:outline-none"
              />
              <textarea
                required
                rows={4}
                value={docContent}
                onChange={(e) => setDocContent(e.target.value)}
                placeholder="Paste policy markdown or plain text here..."
                className="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm focus:border-emerald-500 focus:outline-none"
              />
              <div className="flex items-center justify-between">
                {ingestNotice ? (
                  <span className="text-xs font-medium text-emerald-700">
                    {ingestNotice}
                  </span>
                ) : (
                  <span className="text-xs text-slate-500">
                    Chunks are embedded via pgvector immediately.
                  </span>
                )}
                <button
                  type="submit"
                  disabled={ingesting}
                  className="rounded-lg bg-emerald-600 px-4 py-1.5 text-xs font-semibold text-white hover:bg-emerald-700 disabled:opacity-50"
                >
                  {ingesting ? "Ingesting..." : "Ingest Document"}
                </button>
              </div>
            </div>
          </form>
        )}

        {/* Quick Prompt Chips */}
        <div className="mb-4 flex flex-wrap gap-2">
          {QUICK_PROMPTS.map((prompt) => (
            <button
              key={prompt}
              type="button"
              disabled={sending}
              onClick={() => sendMessage(prompt)}
              className="inline-flex items-center gap-1.5 rounded-full border border-slate-200 bg-white px-3 py-1.5 text-xs font-medium text-slate-700 transition hover:border-emerald-300 hover:bg-emerald-50 hover:text-emerald-800 disabled:opacity-50"
            >
              <Sparkles className="h-3.5 w-3.5 text-emerald-600" />
              {prompt}
            </button>
          ))}
        </div>

        {error && (
          <div className="mb-3 rounded-lg border border-red-200 bg-red-50 px-4 py-2 text-sm text-red-700">
            {error}
          </div>
        )}

        {/* Chat Thread */}
        <div className="flex flex-1 flex-col overflow-hidden rounded-2xl border border-slate-200 bg-white shadow-sm">
          <div className="flex-1 space-y-4 overflow-y-auto p-4 sm:p-6">
            {messages.map((msg, idx) => (
              <div
                key={idx}
                className={`flex gap-3 ${
                  msg.role === "user" ? "justify-end" : "justify-start"
                }`}
              >
                {msg.role === "assistant" && (
                  <div className="flex h-8 w-8 shrink-0 items-center justify-center rounded-full bg-emerald-100 text-emerald-700">
                    <Bot className="h-4 w-4" />
                  </div>
                )}
                <div
                  className={`max-w-[85%] rounded-2xl px-4 py-3 text-sm leading-relaxed ${
                    msg.role === "user"
                      ? "whitespace-pre-wrap bg-emerald-600 text-white"
                      : "bg-slate-100 text-slate-800"
                  }`}
                >
                  {msg.role === "user" ? (
                    msg.content
                  ) : (
                    <ReactMarkdown
                      remarkPlugins={[remarkGfm]}
                      components={{
                        h1: ({ children }) => (
                          <h1 className="mb-2 text-base font-bold text-slate-900">
                            {children}
                          </h1>
                        ),
                        h2: ({ children }) => (
                          <h2 className="mb-2 mt-3 text-sm font-bold text-slate-900 first:mt-0">
                            {children}
                          </h2>
                        ),
                        h3: ({ children }) => (
                          <h3 className="mb-1.5 mt-2.5 text-sm font-semibold text-slate-900 first:mt-0">
                            {children}
                          </h3>
                        ),
                        p: ({ children }) => (
                          <p className="mb-2.5 last:mb-0">{children}</p>
                        ),
                        ul: ({ children }) => (
                          <ul className="mb-2.5 list-disc space-y-1 pl-5 last:mb-0">
                            {children}
                          </ul>
                        ),
                        ol: ({ children }) => (
                          <ol className="mb-2.5 list-decimal space-y-2 pl-5 last:mb-0">
                            {children}
                          </ol>
                        ),
                        li: ({ children }) => (
                          <li className="leading-relaxed">{children}</li>
                        ),
                        strong: ({ children }) => (
                          <strong className="font-semibold text-slate-900">
                            {children}
                          </strong>
                        ),
                        blockquote: ({ children }) => (
                          <blockquote className="my-2 border-l-4 border-emerald-400 bg-emerald-50/60 py-1 pl-3 text-slate-700">
                            {children}
                          </blockquote>
                        ),
                        hr: () => <hr className="my-3 border-slate-200" />,
                        code: ({ children }) => (
                          <code className="rounded bg-white px-1.5 py-0.5 font-mono text-xs font-medium text-emerald-700 ring-1 ring-slate-200">
                            {children}
                          </code>
                        ),
                        table: ({ children }) => (
                          <div className="my-2.5 overflow-x-auto rounded-lg border border-slate-200 bg-white">
                            <table className="w-full border-collapse text-left text-xs">
                              {children}
                            </table>
                          </div>
                        ),
                        thead: ({ children }) => (
                          <thead className="bg-slate-50 text-slate-700">
                            {children}
                          </thead>
                        ),
                        th: ({ children }) => (
                          <th className="whitespace-nowrap border-b border-slate-200 px-3 py-2 font-semibold">
                            {children}
                          </th>
                        ),
                        td: ({ children }) => (
                          <td className="border-b border-slate-100 px-3 py-2 align-top">
                            {children}
                          </td>
                        ),
                      }}
                    >
                      {msg.content}
                    </ReactMarkdown>
                  )}
                </div>
                {msg.role === "user" && (
                  <div className="flex h-8 w-8 shrink-0 items-center justify-center rounded-full bg-slate-200 text-slate-700">
                    <UserIcon className="h-4 w-4" />
                  </div>
                )}
              </div>
            ))}

            {sending && (
              <div className="flex items-center gap-3">
                <div className="flex h-8 w-8 items-center justify-center rounded-full bg-emerald-100 text-emerald-700">
                  <Bot className="h-4 w-4" />
                </div>
                <div className="rounded-2xl bg-slate-100 px-4 py-2.5 text-sm text-slate-500">
                  Querying inventory &amp; policies...
                </div>
              </div>
            )}
            <div ref={bottomRef} />
          </div>

          {/* Input Bar */}
          <form
            onSubmit={handleSubmit}
            className="flex items-center gap-2 border-t border-slate-200 bg-slate-50 p-3"
          >
            <input
              type="text"
              value={input}
              onChange={(e) => setInput(e.target.value)}
              placeholder="Ask PharmaHelp AI (e.g. 'Draft a purchase request for Seclo 20mg')..."
              disabled={sending}
              className="flex-1 rounded-xl border border-slate-300 bg-white px-4 py-2.5 text-sm focus:border-emerald-500 focus:outline-none disabled:opacity-50"
            />
            <button
              type="submit"
              disabled={sending || !input.trim()}
              className="inline-flex items-center gap-1.5 rounded-xl bg-emerald-600 px-4 py-2.5 text-sm font-semibold text-white hover:bg-emerald-700 disabled:opacity-50"
            >
              <Send className="h-4 w-4" />
              Send
            </button>
          </form>
        </div>
      </main>
    </div>
  );
}