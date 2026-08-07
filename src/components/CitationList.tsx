import { ExternalLink } from "lucide-react";
import type { Citation } from "@/lib/types";

interface CitationListProps {
  citations: Citation[];
}

export function CitationList({ citations }: CitationListProps) {
  return (
    <ol className="space-y-3">
      {citations.map((citation) => (
        <li key={citation.id} className="flex gap-3">
          <span className="flex h-5 w-5 shrink-0 items-center justify-center rounded-full bg-gold/15 text-[10px] font-bold text-gold">
            {citation.id}
          </span>
          <div className="min-w-0 flex-1">
            <a
              href={citation.url}
              target="_blank"
              rel="noopener noreferrer"
              className="group flex items-start gap-1.5 text-sm font-medium text-text-primary hover:text-gold"
            >
              {citation.title}
              <ExternalLink className="mt-0.5 h-3 w-3 shrink-0 opacity-0 transition group-hover:opacity-100" />
            </a>
            <p className="mt-0.5 text-[11px] text-text-muted">
              {citation.source}
            </p>
            <p className="mt-1.5 text-xs leading-relaxed text-text-muted">
              {citation.excerpt}
            </p>
          </div>
        </li>
      ))}
    </ol>
  );
}
