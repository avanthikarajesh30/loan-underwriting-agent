import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { getLLMProviders, updateLLMProvider } from '../api/client';
import { Bot, CheckCircle, XCircle } from 'lucide-react';

export default function SettingsPage() {
  const queryClient = useQueryClient();

  const { data } = useQuery({
    queryKey: ['llm-providers'],
    queryFn: getLLMProviders,
  });

  const switchProvider = useMutation({
    mutationFn: updateLLMProvider,
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ['llm-providers'] }),
  });

  return (
    <div className="p-8 max-w-2xl">
      <h1 className="text-2xl font-bold text-slate-900 mb-2">Settings</h1>
      <p className="text-sm text-slate-500 mb-8">Configure LLM provider for agent reasoning</p>

      <div className="bg-white rounded-xl border border-slate-200 shadow-sm">
        <div className="p-4 border-b border-slate-200">
          <h2 className="font-semibold flex items-center gap-2">
            <Bot className="w-5 h-5" /> LLM Provider
          </h2>
          <p className="text-sm text-slate-500 mt-1">
            Current: <strong>{data?.current || '...'}</strong>
          </p>
        </div>
        <div className="p-4 space-y-3">
          {data?.providers?.map(provider => {
            const active = data.current === provider.name;
            return (
              <div
                key={provider.name}
                className={`flex items-center justify-between p-4 rounded-lg border-2 transition-colors ${
                  active ? 'border-blue-500 bg-blue-50' : 'border-slate-200 hover:border-slate-300'
                }`}
              >
                <div>
                  <div className="flex items-center gap-2">
                    <h3 className="font-medium capitalize">{provider.name}</h3>
                    {provider.configured ? (
                      <CheckCircle className="w-4 h-4 text-green-500" />
                    ) : (
                      <XCircle className="w-4 h-4 text-red-400" />
                    )}
                  </div>
                  <p className="text-sm text-slate-500">Model: {provider.model}</p>
                  {provider.base_url && (
                    <p className="text-xs text-slate-400">{provider.base_url}</p>
                  )}
                </div>
                {!active && (
                  <button
                    onClick={() => switchProvider.mutate(provider.name)}
                    disabled={switchProvider.isPending}
                    className="px-3 py-1.5 text-sm bg-slate-800 text-white rounded-lg hover:bg-slate-900 disabled:opacity-50"
                  >
                    Switch
                  </button>
                )}
                {active && (
                  <span className="text-sm text-blue-600 font-medium">Active</span>
                )}
              </div>
            );
          })}
        </div>
      </div>

      <div className="mt-8 bg-white rounded-xl border border-slate-200 p-6 shadow-sm">
        <h2 className="font-semibold mb-3">Quick Start Guide</h2>
        <ol className="text-sm text-slate-600 space-y-2 list-decimal list-inside">
          <li>Set API keys in <code className="bg-slate-100 px-1.5 py-0.5 rounded text-xs">.env</code> file</li>
          <li>Generate synthetic data: <code className="bg-slate-100 px-1.5 py-0.5 rounded text-xs">make generate-data</code></li>
          <li>Train models: <code className="bg-slate-100 px-1.5 py-0.5 rounded text-xs">make train-all</code></li>
          <li>Start backend: <code className="bg-slate-100 px-1.5 py-0.5 rounded text-xs">make serve</code></li>
          <li>Start frontend: <code className="bg-slate-100 px-1.5 py-0.5 rounded text-xs">make frontend</code></li>
          <li>Submit a loan application and click "Run Underwriting"</li>
        </ol>
      </div>
    </div>
  );
}
