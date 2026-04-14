import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { getModelStatus, reloadModels, getModelMetrics } from '../api/client';
import { RefreshCw, CheckCircle, XCircle, Cpu } from 'lucide-react';
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from 'recharts';

export default function ModelManagement() {
  const queryClient = useQueryClient();

  const { data: status } = useQuery({
    queryKey: ['model-status'],
    queryFn: getModelStatus,
  });

  const { data: creditMetrics } = useQuery({
    queryKey: ['model-metrics', 'credit_risk'],
    queryFn: () => getModelMetrics('credit_risk'),
    retry: false,
  });

  const { data: fraudMetrics } = useQuery({
    queryKey: ['model-metrics', 'fraud_detection'],
    queryFn: () => getModelMetrics('fraud_detection'),
    retry: false,
  });

  const reload = useMutation({
    mutationFn: reloadModels,
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ['model-status'] }),
  });

  const creditHistory = creditMetrics?.history
    ? creditMetrics.history.train_loss.map((_: number, i: number) => ({
        epoch: i + 1,
        train_loss: creditMetrics.history.train_loss[i],
        val_loss: creditMetrics.history.val_loss[i],
        val_auc: creditMetrics.history.val_auc[i],
      }))
    : [];

  const fraudHistory = fraudMetrics?.history
    ? fraudMetrics.history.train_loss.map((_: number, i: number) => ({
        epoch: i + 1,
        train_loss: fraudMetrics.history.train_loss[i],
        val_loss: fraudMetrics.history.val_loss[i],
      }))
    : [];

  return (
    <div className="p-8">
      <div className="flex items-center justify-between mb-8">
        <div>
          <h1 className="text-2xl font-bold text-slate-900">Model Management</h1>
          <p className="text-sm text-slate-500 mt-1">PyTorch model status and training metrics</p>
        </div>
        <button
          onClick={() => reload.mutate()}
          disabled={reload.isPending}
          className="flex items-center gap-2 px-4 py-2.5 bg-slate-800 text-white rounded-lg hover:bg-slate-900 text-sm font-medium disabled:opacity-50"
        >
          <RefreshCw className={`w-4 h-4 ${reload.isPending ? 'animate-spin' : ''}`} />
          Reload Models
        </button>
      </div>

      {/* Model Status Cards */}
      <div className="grid grid-cols-2 gap-6 mb-8">
        {['credit_risk', 'fraud_detection'].map(name => {
          const model = (status as any)?.[name];
          const loaded = model?.loaded;
          return (
            <div key={name} className="bg-white rounded-xl border border-slate-200 p-6 shadow-sm">
              <div className="flex items-center gap-3 mb-3">
                <Cpu className="w-5 h-5 text-slate-500" />
                <h3 className="font-semibold capitalize">{name.replace('_', ' ')}</h3>
                {loaded ? (
                  <CheckCircle className="w-5 h-5 text-green-500 ml-auto" />
                ) : (
                  <XCircle className="w-5 h-5 text-red-500 ml-auto" />
                )}
              </div>
              <p className="text-sm text-slate-500">
                {loaded ? 'Model loaded and ready' : 'Model not loaded — run training first'}
              </p>
              {model?.checkpoint && (
                <p className="text-xs text-slate-400 mt-2 font-mono">{model.checkpoint}</p>
              )}
            </div>
          );
        })}
      </div>

      {/* Training Charts */}
      {creditHistory.length > 0 && (
        <div className="bg-white rounded-xl border border-slate-200 p-6 shadow-sm mb-6">
          <h3 className="font-semibold mb-4">Credit Risk — Training History</h3>
          <div className="grid grid-cols-2 gap-4 mb-4 text-sm">
            <div><span className="text-slate-500">Best Val AUC:</span> <strong>{creditMetrics?.best_val_auc?.toFixed(4)}</strong></div>
            <div><span className="text-slate-500">Final Epoch:</span> <strong>{creditMetrics?.final_epoch}</strong></div>
          </div>
          <ResponsiveContainer width="100%" height={250}>
            <LineChart data={creditHistory}>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis dataKey="epoch" fontSize={12} />
              <YAxis fontSize={12} />
              <Tooltip />
              <Line type="monotone" dataKey="train_loss" stroke="#3b82f6" name="Train Loss" dot={false} />
              <Line type="monotone" dataKey="val_loss" stroke="#ef4444" name="Val Loss" dot={false} />
              <Line type="monotone" dataKey="val_auc" stroke="#16a34a" name="Val AUC" dot={false} />
            </LineChart>
          </ResponsiveContainer>
        </div>
      )}

      {fraudHistory.length > 0 && (
        <div className="bg-white rounded-xl border border-slate-200 p-6 shadow-sm">
          <h3 className="font-semibold mb-4">Fraud Detection — Training History</h3>
          <div className="grid grid-cols-2 gap-4 mb-4 text-sm">
            <div><span className="text-slate-500">Best Val Loss:</span> <strong>{fraudMetrics?.best_val_loss?.toFixed(6)}</strong></div>
            <div><span className="text-slate-500">Fraud Threshold:</span> <strong>{fraudMetrics?.threshold?.toFixed(6)}</strong></div>
          </div>
          <ResponsiveContainer width="100%" height={250}>
            <LineChart data={fraudHistory}>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis dataKey="epoch" fontSize={12} />
              <YAxis fontSize={12} />
              <Tooltip />
              <Line type="monotone" dataKey="train_loss" stroke="#3b82f6" name="Train Loss" dot={false} />
              <Line type="monotone" dataKey="val_loss" stroke="#ef4444" name="Val Loss" dot={false} />
            </LineChart>
          </ResponsiveContainer>
        </div>
      )}

      {!creditHistory.length && !fraudHistory.length && (
        <div className="bg-white rounded-xl border border-slate-200 p-8 text-center shadow-sm">
          <p className="text-slate-400">No training metrics available. Run <code className="bg-slate-100 px-2 py-1 rounded text-sm">make train-all</code> to train models.</p>
        </div>
      )}
    </div>
  );
}
