"use client";

import { motion, AnimatePresence } from "framer-motion";
import { Send } from "lucide-react";
import { useState } from "react";
import { EXAMPLE_PROMPTS } from "@/lib/mock-data";

const MAX_QUERY_CHARS = 500;
const MAX_LINE_CHARS = 50;

/** Soft-wrap so no line exceeds maxChars, then cap total length. */
function formatQuery(
  value: string,
  maxLine = MAX_LINE_CHARS,
  maxTotal = MAX_QUERY_CHARS,
): string {
  const wrapped = value
    .split("\n")
    .map((line) => {
      if (line.length <= maxLine) return line;
      const chunks: string[] = [];
      let remaining = line;
      while (remaining.length > maxLine) {
        let breakAt = remaining.lastIndexOf(" ", maxLine);
        if (breakAt <= 0) breakAt = maxLine;
        chunks.push(remaining.slice(0, breakAt));
        remaining = remaining.slice(breakAt).replace(/^\s+/, "");
      }
      if (remaining) chunks.push(remaining);
      return chunks.join("\n");
    })
    .join("\n");

  return wrapped.slice(0, maxTotal);
}

function charCount(value: string) {
  return value.length;
}

interface QuestionOverlayProps {
  visible: boolean;
  onSubmit: (question: string) => void;
}

export function QuestionOverlay({ visible, onSubmit }: QuestionOverlayProps) {
  const [value, setValue] = useState("");

  return (
    <AnimatePresence>
      {visible && (
        <motion.div
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          exit={{ opacity: 0 }}
          className="absolute inset-0 z-20 flex items-center justify-center bg-bg-deep/60 backdrop-blur-sm"
        >
          <motion.form
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0, y: 10 }}
            onSubmit={(e) => {
              e.preventDefault();
              const q = value.trim();
              if (q) {
                onSubmit(q);
                setValue("");
              }
            }}
            className="w-full max-w-[50ch] px-4"
          >
            <label
              htmlFor="question-overlay"
              className="mb-3 block text-center text-2xl text-text-primary"
            >
              Ask Deliber8 a civic question
            </label>
            <div className="relative">
              <textarea
                id="question-overlay"
                name="question"
                rows={6}
                maxLength={MAX_QUERY_CHARS}
                value={value}
                onChange={(e) => setValue(formatQuery(e.target.value))}
                placeholder="What can be built on this vacant parcel?"
                className="chatbox-line resize-none rounded-2xl border border-gold/40 bg-bg-panel px-4 py-4 pr-14 text-sm text-text-primary placeholder:text-text-muted focus:border-gold focus:outline-none focus:ring-1 focus:ring-gold/40"
              />
              <button
                type="submit"
                className="absolute bottom-3 right-3 flex h-9 w-9 items-center justify-center rounded-xl bg-gold text-bg-deep transition hover:bg-gold/90"
              >
                <Send className="h-4 w-4" />
              </button>
            </div>
            <p className="mt-2 text-center text-[10px] text-gold-dim">
              {charCount(value)}/{MAX_QUERY_CHARS}
            </p>
            <div className="mt-4 flex flex-wrap justify-center gap-2">
              {EXAMPLE_PROMPTS.map((prompt) => (
                <button
                  key={prompt}
                  type="button"
                  onClick={() => onSubmit(prompt)}
                  className="rounded-full border border-border bg-bg-elevated px-3 py-1.5 text-xs text-text-muted transition hover:border-gold/40 hover:text-text-primary"
                >
                  {prompt.length > 45 ? `${prompt.slice(0, 45)}…` : prompt}
                </button>
              ))}
            </div>
          </motion.form>
        </motion.div>
      )}
    </AnimatePresence>
  );
}

interface QuestionInputBarProps {
  visible: boolean;
  onSubmit: (question: string) => void;
  disabled?: boolean;
}

export function QuestionInputBar({
  visible,
  onSubmit,
  disabled,
}: QuestionInputBarProps) {
  const [value, setValue] = useState("");

  if (!visible) return null;

  return (
    <div className="absolute bottom-0 left-0 right-0 z-10 border-t border-gold/20 bg-bg-panel/95 p-4 backdrop-blur-md">
      <form
        onSubmit={(e) => {
          e.preventDefault();
          const q = value.trim();
          if (q) {
            onSubmit(q);
            setValue("");
          }
        }}
        className="mx-auto flex max-w-[50ch] items-end gap-3"
      >
        <textarea
          name="question"
          rows={3}
          disabled={disabled}
          maxLength={MAX_QUERY_CHARS}
          value={value}
          onChange={(e) => setValue(formatQuery(e.target.value))}
          placeholder="Ask about land development or transportation…"
          className="chatbox-line flex-1 resize-none rounded-xl border border-gold/40 bg-bg-elevated px-4 py-3 text-sm text-text-primary placeholder:text-text-muted focus:border-gold focus:outline-none disabled:opacity-50"
        />
        <button
          type="submit"
          disabled={disabled}
          className="flex shrink-0 items-center gap-2 rounded-xl bg-gold px-5 py-3 text-sm font-semibold text-bg-deep transition hover:bg-gold/90 disabled:opacity-50"
        >
          <Send className="h-4 w-4" />
          Ask
        </button>
      </form>
      <p className="mx-auto mt-1.5 max-w-[50ch] text-right text-[10px] text-gold-dim">
        {charCount(value)}/{MAX_QUERY_CHARS}
      </p>
    </div>
  );
}
