import { MessageSquare } from "lucide-react";

export default function ChatPage() {
  return (
    <main className="section-container py-10">
      <div className="mb-8">
        <p className="text-sm font-medium text-accent-secondary">AI Mentor</p>
        <h1 className="mt-2 text-3xl font-semibold tracking-tight text-text-primary">Your placement mentor</h1>
        <p className="mt-2 max-w-2xl text-sm leading-6 text-text-secondary">
          Ask questions, get plan adjustments, and understand concepts with context from your profile.
        </p>
      </div>

      <div className="surface-card p-8">
        <div className="flex flex-col items-center justify-center py-10 text-center">
          <div className="flex h-12 w-12 items-center justify-center rounded-[12px] border border-border-subtle bg-bg-secondary text-accent-secondary">
            <MessageSquare size={22} />
          </div>
          <h2 className="mt-4 text-lg font-semibold text-text-primary">AI mentor chat coming in Phase 6</h2>
          <p className="mt-2 max-w-md text-sm leading-6 text-text-secondary">
            The mentor will be able to replan your week, explain concepts, and help you prepare for target companies.
          </p>
        </div>
      </div>
    </main>
  );
}
