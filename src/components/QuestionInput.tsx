"use client";

import { motion, AnimatePresence } from "framer-motion";
import { Send } from "lucide-react";
import { EXAMPLE_PROMPTS } from "@/lib/mock-data";

interface QuestionOverlayProps {
  visible: boolean;
  onSubmit: (question: string) => void;
}

export function QuestionOverlay({ visible, onSubmit }: QuestionOverlayProps) {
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
              const fd = new FormData(e.currentTarget);
              const q = (fd.get("question") as string)?.trim();
              if (q) onSubmit(q);
            }}
            className="w-full max-w-xl px-4"
          >
            <label
              htmlFor="question-overlay"
              className="mb-3 block text-center font-serif text-2xl text-text-primary"
            >
              Ask Deliber8 a civic question
            </label>
            <div className="relative">
              <textarea
                id="question-overlay"
                name="question"
                rows={3}
                placeholder="What can be built on this vacant parcel?"
                className="w-full resize-none rounded-2xl border border-border bg-bg-panel px-4 py-4 pr-14 text-sm text-text-primary placeholder:text-text-muted focus:border-gold/50 focus:outline-none focus:ring-1 focus:ring-gold/30"
              />
              <button
                type="submit"
                className="absolute bottom-3 right-3 flex h-9 w-9 items-center justify-center rounded-xl bg-gold text-bg-deep transition hover:bg-gold/90"
              >
                <Send className="h-4 w-4" />
              </button>
            </div>
            <div className="mt-4 flex flex-wrap justify-center gap-2">
              {EXAMPLE_PROMPTS.map((prompt) => (
                <button
                  key={prompt}
                  type="button"
                  onClick={() => onSubmit(prompt)}
                  className="rounded-full border border-border bg-bg-elevated px-3 py-1.5 text-xs text-text-muted transition hover:border-gold/40 hover:text-text-primary"
                >
                  {prompt.length > 55 ? `${prompt.slice(0, 55)}…` : prompt}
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
  if (!visible) return null;

  return (
    <div className="absolute bottom-0 left-0 right-0 z-10 border-t border-border bg-bg-panel/95 p-4 backdrop-blur-md">
      <form
        onSubmit={(e) => {
          e.preventDefault();
          const fd = new FormData(e.currentTarget);
          const q = (fd.get("question") as string)?.trim();
          if (q) {
            onSubmit(q);
            e.currentTarget.reset();
          }
        }}
        className="mx-auto flex max-w-3xl gap-3"
      >
        <input
          name="question"
          type="text"
          disabled={disabled}
          placeholder="Ask about land development or transportation in Hialeah…"
          className="flex-1 rounded-xl border border-border bg-bg-elevated px-4 py-3 text-sm text-text-primary placeholder:text-text-muted focus:border-gold/50 focus:outline-none disabled:opacity-50"
        />
        <button
          type="submit"
          disabled={disabled}
          className="flex items-center gap-2 rounded-xl bg-gold px-5 py-3 text-sm font-semibold text-bg-deep transition hover:bg-gold/90 disabled:opacity-50"
        >
          <Send className="h-4 w-4" />
          Ask
        </button>
      </form>
    </div>
  );
}
