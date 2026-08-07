"use client";

import { motion } from "framer-motion";
import { Sparkles } from "lucide-react";
import { DEMO_QUESTION } from "@/lib/mock-data";

interface DemoPromptCardProps {
  onTryDemo: () => void;
}

export function DemoPromptCard({ onTryDemo }: DemoPromptCardProps) {
  return (
    <motion.div
      initial={{ opacity: 0, y: 12, scale: 0.98 }}
      animate={{ opacity: 1, y: 0, scale: 1 }}
      transition={{ duration: 0.5, ease: "easeOut" }}
      className="absolute left-1/2 top-1/2 z-10 w-full max-w-md -translate-x-1/2 -translate-y-1/2 px-4"
    >
      <div className="rounded-2xl border border-gold/30 bg-bg-panel/95 p-6 shadow-2xl shadow-black/40 backdrop-blur-md">
        <div className="mb-4 flex items-center gap-2">
          <Sparkles className="h-4 w-4 text-gold" />
          <span className="text-xs uppercase tracking-[0.15em] text-gold-dim">
            Demo question
          </span>
        </div>
        <h2 className="font-serif text-xl leading-snug text-text-primary">
          {DEMO_QUESTION}
        </h2>
        <p className="mt-3 text-sm leading-relaxed text-text-muted">
          Watch 8 municipal experts research, deliberate, and synthesize a
          cited recommendation — with trade-offs made explicit.
        </p>
        <button
          type="button"
          onClick={onTryDemo}
          className="mt-6 w-full rounded-xl bg-gold px-4 py-3 text-sm font-semibold text-bg-deep transition hover:bg-gold/90"
        >
          Try this example
        </button>
      </div>
    </motion.div>
  );
}
