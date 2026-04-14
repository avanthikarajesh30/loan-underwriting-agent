import { useParams } from 'react-router-dom';
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { getApplication, getDecision, getTraces, triggerUnderwriting } from '../api/client';
import DecisionCard from '../components/DecisionCard';
import AgentReasoningChain from '../components/AgentReasoningChain';
import RiskGauge from '../components/RiskGauge';
import { Play, ArrowLeft, Loader2 } from 'lucide-react';
import { Link } from 'react-router-dom';

export default function ApplicationDetail() {
  const { id } = useParams<{ id: string }>();
  const queryClient = useQueryClient();

  const { data: app, isLoading } = useQuery({
    queryKey: ['application', id],
    queryFn: () => getApplication(id!),
    enabled: !!id,
    refetchInterval: 3000,
  });

  const { data: decision } = useQuery({
    queryKey: ['decision', id],
    queryFn: () => getDecision(id!),
    enabled: !!id && app?.status === 'decided',
    retry: false,
  });

  const { data: traces } = useQuery({
    queryKey: ['traces', id],
    queryFn: () => getTraces(id!),
    enabled: !!id && app?.status === 'decided',
    retry: false,
  });

  const underwrite = useMutation({
    mutationFn: () => triggerUnderwriting(id!),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['application', id] });
    },
  });

  if (isLoading) return <div className="p-8 text-center">Loading...</div>;
  if (!app) return <div className="p-8 text-center text-red-500">Application not found</div>;

  return (
    <div className="p-8 max-w-4xl">
      <Link to="/" className="flex items-center gap-2 text-sm text-slate-500 hover:text-blue-600 mb-6 no-underline">
        <ArrowLeft className="w-4 h-4" /> Back to Dashboard
      </Link>

      <div className="flex items-start justify-between mb-6">
        <div>
          <h1 className="text-2xl font-bold text-slate-900">{app.applicant_name}</h1>
          <p className="text-sm text-slate-500 mt-1">Application ID: {app.id}</p>
        </div>
        {app.status === 'pending' && (
          <button
            onClick={() => underwrite.mutate()}
            disabled={underwrite.isPending}
            className="flex items-center gap-2 px-4 py-2.5 bg-green-600 text-white rounded-lg hover:bg-green-700 text-sm font-medium disabled:opacity-50"
          >
            {underwrite.isPending ? <Loader2 className="w-4 h-4 animate-spin" /> : <Play className="w-4 h-4" />}
            Run Underwriting
          </button>
        )}
        {app.status === 'processing' && (
          <span className="flex items-center gap-2 px-4 py-2.5 bg-blue-50 text-blue-700 rounded-lg text-sm font-medium">
            <Loader2 className="w-4 h-4 animate-spin" /> Processing...
          </span>
        )}
      </div>

      {/* Application Details */}
      <div className="bg-white rounded-xl border border-slate-200 p-6 mb-6 shadow-sm">
        <h2 className="text-lg font-semibold mb-4">Application Details</h2>
        <div className="grid grid-cols-3 gap-4 text-sm">
          <div><span className="text-slate-500">Annual Income:</span> <strong>${app.annual_income.toLocaleString()}</strong></div>
          <div><span className="text-slate-500">Credit Score:</span> <strong>{app.credit_score}</strong></div>
          <div><span className="text-slate-500">DTI Ratio:</span> <strong>{(app.debt_to_income * 100).toFixed(1)}%</strong></div>
          <div><span className="text-slate-500">Loan Amount:</span> <strong>${app.loan_amount.toLocaleString()}</strong></div>
          <div><span className="text-slate-500">Loan Purpose:</span> <strong className="capitalize">{app.loan_purpose}</strong></div>
          <div><span className="text-slate-500">Employment:</span> <strong>{app.employment_years} years</strong></div>
          <div><span className="text-slate-500">Property Value:</span> <strong>{app.property_value ? `$${app.property_value.toLocaleString()}` : 'N/A'}</strong></div>
          <div><span className="text-slate-500">Existing Debts:</span> <strong>${app.existing_debts.toLocaleString()}</strong></div>
          <div><span className="text-slate-500">Delinquencies:</span> <strong>{app.payment_history_delinquencies}</strong></div>
        </div>
      </div>

      {/* Decision */}
      {decision && (
        <div className="mb-6">
          <DecisionCard decision={decision} />
        </div>
      )}

      {/* Risk Gauges */}
      {decision && (decision.credit_risk_score !== null || decision.fraud_score !== null) && (
        <div className="bg-white rounded-xl border border-slate-200 p-6 mb-6 shadow-sm">
          <h2 className="text-lg font-semibold mb-4">Risk Assessment</h2>
          <div className="flex justify-around">
            {decision.credit_risk_score !== null && (
              <RiskGauge score={decision.credit_risk_score} label="Default Probability" />
            )}
            {decision.fraud_score !== null && (
              <RiskGauge score={Math.min(decision.fraud_score * 10, 1)} label="Fraud Risk" />
            )}
          </div>
        </div>
      )}

      {/* Agent Traces */}
      {traces && traces.length > 0 && (
        <div className="bg-white rounded-xl border border-slate-200 p-6 shadow-sm">
          <AgentReasoningChain traces={traces} />
        </div>
      )}
    </div>
  );
}
