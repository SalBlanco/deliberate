"use client";

import { ChevronDown, ExternalLink, Plus } from "lucide-react";
import { useState } from "react";
import {
  CORPUS_SOURCES,
  EMBEDDED_GUIDES,
  MOCK_CHATS,
  MOCK_PROJECTS,
  STATIC_RESOURCES,
} from "@/lib/mock-data";
import type { DeliberationPhase } from "@/lib/types";

function categoryLabel(category: string) {
  return category === "land-use" ? "Land Use" : "Transportation";
}

interface SidebarAccordionProps {
  phase: DeliberationPhase;
  onSelectChat: (question: string) => void;
  onNewChat: () => void;
}

export function SidebarAccordion({
  phase,
  onSelectChat,
  onNewChat,
}: SidebarAccordionProps) {
  const [openSections, setOpenSections] = useState({
    projects: false,
    chats: true,
    resources: false,
  });

  const toggle = (key: keyof typeof openSections) => {
    setOpenSections((prev) => ({ ...prev, [key]: !prev[key] }));
  };

  return (
    <aside className="flex h-full w-[280px] shrink-0 flex-col border-r border-border bg-bg-panel">
      <div className="border-b border-border px-4 py-5">
        <p className="font-serif text-xs uppercase tracking-[0.2em] text-gold-dim">
          Navigation
        </p>
      </div>

      <div className="flex-1 overflow-y-auto">
        {/* Projects */}
        <section className="border-b border-border">
          <button
            type="button"
            onClick={() => toggle("projects")}
            className="flex w-full items-center justify-between px-4 py-3 text-left text-sm font-medium text-text-primary transition hover:bg-bg-elevated"
          >
            Projects
            <ChevronDown
              className={`h-4 w-4 text-text-muted transition ${openSections.projects ? "rotate-180" : ""}`}
            />
          </button>
          {openSections.projects && (
            <div className="space-y-1 px-2 pb-3">
              {MOCK_PROJECTS.map((project) => (
                <button
                  key={project.id}
                  type="button"
                  className="w-full rounded-lg px-3 py-2.5 text-left transition hover:bg-bg-elevated"
                >
                  <p className="text-sm text-text-primary">{project.title}</p>
                  <span className="mt-1 inline-block rounded-full bg-bg-elevated px-2 py-0.5 text-[10px] uppercase tracking-wide text-text-muted">
                    {categoryLabel(project.category)}
                  </span>
                </button>
              ))}
            </div>
          )}
        </section>

        {/* Chats */}
        <section className="border-b border-border">
          <button
            type="button"
            onClick={() => toggle("chats")}
            className="flex w-full items-center justify-between px-4 py-3 text-left text-sm font-medium text-text-primary transition hover:bg-bg-elevated"
          >
            Chats
            <ChevronDown
              className={`h-4 w-4 text-text-muted transition ${openSections.chats ? "rotate-180" : ""}`}
            />
          </button>
          {openSections.chats && (
            <div className="space-y-1 px-2 pb-3">
              <button
                type="button"
                onClick={onNewChat}
                className="mb-2 flex w-full items-center gap-2 rounded-lg border border-dashed border-border px-3 py-2 text-sm text-gold transition hover:border-gold/50 hover:bg-bg-elevated"
              >
                <Plus className="h-4 w-4" />
                New chat
              </button>
              {MOCK_CHATS.map((chat) => (
                <button
                  key={chat.id}
                  type="button"
                  onClick={() => onSelectChat(chat.question)}
                  className="w-full rounded-lg px-3 py-2.5 text-left transition hover:bg-bg-elevated"
                >
                  <div className="flex items-start gap-2">
                    <span
                      className={`mt-1.5 h-2 w-2 shrink-0 rounded-full ${
                        chat.status === "complete"
                          ? "bg-for"
                          : phase !== "idle"
                            ? "animate-pulse bg-gold"
                            : "bg-neutral"
                      }`}
                    />
                    <div className="min-w-0 flex-1">
                      <p className="truncate text-sm text-text-primary">
                        {chat.question}
                      </p>
                      <p className="mt-1 line-clamp-2 text-xs text-text-muted">
                        {chat.summary}
                      </p>
                    </div>
                  </div>
                </button>
              ))}
            </div>
          )}
        </section>

        {/* Resources */}
        <section>
          <button
            type="button"
            onClick={() => toggle("resources")}
            className="flex w-full items-center justify-between px-4 py-3 text-left text-sm font-medium text-text-primary transition hover:bg-bg-elevated"
          >
            Educational Resources
            <ChevronDown
              className={`h-4 w-4 text-text-muted transition ${openSections.resources ? "rotate-180" : ""}`}
            />
          </button>
          {openSections.resources && (
            <div className="space-y-4 px-4 pb-4">
              <ResourceGroup title="Quick links" items={STATIC_RESOURCES} />
              <ResourceGroup title="In-app guides" items={EMBEDDED_GUIDES} />
              <ResourceGroup
                title="Corpus sources"
                items={CORPUS_SOURCES}
                showExternal
              />
            </div>
          )}
        </section>
      </div>
    </aside>
  );
}

function ResourceGroup({
  title,
  items,
  showExternal = false,
}: {
  title: string;
  items: { id: string; title: string; description: string; url?: string }[];
  showExternal?: boolean;
}) {
  return (
    <div>
      <p className="mb-2 text-[10px] uppercase tracking-wider text-gold-dim">
        {title}
      </p>
      <div className="space-y-2">
        {items.map((item) => (
          <a
            key={item.id}
            href={item.url ?? "#"}
            target={item.url ? "_blank" : undefined}
            rel={item.url ? "noopener noreferrer" : undefined}
            className="block rounded-lg bg-bg-elevated p-3 transition hover:ring-1 hover:ring-gold/30"
          >
            <div className="flex items-start justify-between gap-2">
              <p className="text-xs font-medium text-text-primary">
                {item.title}
              </p>
              {showExternal && item.url && (
                <ExternalLink className="h-3 w-3 shrink-0 text-text-muted" />
              )}
            </div>
            <p className="mt-1 text-[11px] leading-relaxed text-text-muted">
              {item.description}
            </p>
          </a>
        ))}
      </div>
    </div>
  );
}
