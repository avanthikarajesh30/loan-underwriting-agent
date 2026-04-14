import type { Decision } from '../api/types';
import { CheckCircle, XCircle, AlertTriangle } from 'lucide-react';

const decisionConfig = {
  approved: { icon: CheckCircle, color: 'text-green-600', bg: 'bg-green-50', border: 'border-green-200', label: 'Approved' },
  denied: { icon: XCircle, color: 'text-red-600', bg: 'bg-red-50', border: 'border-red-200', label: 'Denied' },
  manual_review: { icon: AlertTriangle, color: 'text-amber-600', bg: 'bg-amber-50', border: 'border-amber-200', label: 'Manual Review' },
};

export default function DecisionCard({ decision }: { decision: Decision }) {
  const config = decisionConfig[decision.decision] || decisionConfig.manual_review;
  const Icon = config.icon;

  return (
    <div className={`rounded-xl border-2 ${config.border} ${config.bg} p-6`}>
      <div className="flex items-center gap-3 mb-4">
        <Icon className={`w-10 h-10 ${config.color}`} />
        <div>
          <h3 className={`text-2xl font-bold ${config.color}`}>{config.label}</h3>
          <p className="text-sm text-slate-600">
            Confidence: {(decision.confidence * 100).toFixed(1)}% | Provider: {decision.llm_provider_used}
          </p>
        </div>
      </div>

      <div className="grid grid-cols-3 gap-4 mt-4">
        <div className="bg-white rounded-lg p-3 border border-slate-200">
          <p className="text-xs text-slate-500 mb-1">Credit Risk Score</p>
          <p className="text-lg font-bold">
            {decision.credit_risk_score !== null ? (decision.credit_risk_score * 100).toFixed(1) + '%' : 'N/A'}
          </p>
        </div>
        <div className="bg-white rounded-lg p-3 border border-slate-200">
          <p className="text-xs text-slate-500 mb-1">Fraud Score</p>
          <p className="text-lg font-bold">
            {decision.fraud_score !== null ? decision.fraud_score.toFixed(4) : 'N/A'}
          </p>
        </div>
        <div className="bg-white rounded-lg p-3 border border-slate-200">
          <p className="text-xs text-slate-500 mb-1">Compliance</p>
          <p className="text-lg font-bold">
            {decision.compliance_passed === null ? 'N/A' : decision.compliance_passed ? 'Passed' : 'Failed'}
          </p>
        </div>
      </div>

      {decision.reasoning_summary && (
        <div className="mt-4 bg-white rounded-lg p-4 border border-slate-200">
          <p className="text-xs font-medium text-slate-500 mb-2">Reasoning Summary</p>
          <p className="text-sm text-slate-700 whitespace-pre-wrap">{decision.reasoning_summary}</p>
        </div>
      )}
    </div>
  );
}
