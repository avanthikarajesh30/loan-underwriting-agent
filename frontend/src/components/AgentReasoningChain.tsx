import { useState } from 'react';
import type { AgentTrace } from '../api/types';
import { ChevronDown, ChevronRight, Bot, Clock } from 'lucide-react';

const agentLabels: Record<string, { label: string; color: string }> = {
  credit_risk: { label: 'Credit Risk Analyst', color: 'bg-blue-100 text-blue-800' },
  fraud: { label: 'Fraud Investigator', color: 'bg-red-100 text-red-800' },
  compliance: { label: 'Compliance Officer', color: 'bg-green-100 text-green-800' },
  orchestrator: { label: 'Chief Underwriter', color: 'bg-purple-100 text-purple-800' },
};

function TraceItem({ trace }: { trace: AgentTrace }) {
  const [open, setOpen] = useState(false);
  const config = agentLabels[trace.agent_name] || { label: trace.agent_name, color: 'bg-slate-100 text-slate-800' };

  return (
    <div className="border border-slate-200 rounded-lg overflow-hidden">
      <button
        onClick={() => setOpen(!open)}
        className="w-full flex items-center gap-3 p-4 hover:bg-slate-50 transition-colors text-left"
      >
        {open ? <ChevronDown className="w-4 h-4 text-slate-400" /> : <ChevronRight className="w-4 h-4 text-slate-400" />}
        <Bot className="w-5 h-5 text-slate-500" />
        <span className={`px-2.5 py-0.5 rounded-full text-xs font-medium ${config.color}`}>
          {config.label}
        </span>
        {trace.execution_time_ms && (
          <span className="ml-auto flex items-center gap-1 text-xs text-slate-400">
            <Clock className="w-3 h-3" />
            {(trace.execution_time_ms / 1000).toFixed(1)}s
          </span>
        )}
      </button>
      {open && (
        <div className="border-t border-slate-200 p-4 bg-slate-50">
          {trace.reasoning && (
            <div className="mb-3">
              <p className="text-xs font-medium text-slate-500 mb-1">Reasoning</p>
              <p className="text-sm text-slate-700 whitespace-pre-wrap">{trace.reasoning}</p>
            </div>
          )}
          {trace.output_data && (
            <div>
              <p className="text-xs font-medium text-slate-500 mb-1">Output</p>
              <pre className="text-xs bg-white p-3 rounded border border-slate-200 overflow-auto max-h-60">
                {trace.output_data}
              </pre>
            </div>
          )}
        </div>
      )}
    </div>
  );
}

export default function AgentReasoningChain({ traces }: { traces: AgentTrace[] }) {
  if (!traces.length) return <p className="text-sm text-slate-400">No agent traces available.</p>;

  return (
    <div className="space-y-2">
      <h3 className="text-sm font-medium text-slate-700 mb-3">Agent Reasoning Chain</h3>
      {traces.map(trace => (
        <TraceItem key={trace.id} trace={trace} />
      ))}
    </div>
  );
}
