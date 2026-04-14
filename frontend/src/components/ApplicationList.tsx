import { useQuery } from '@tanstack/react-query';
import { Link } from 'react-router-dom';
import { listApplications } from '../api/client';
import { Clock, CheckCircle, Loader2 } from 'lucide-react';

const statusConfig: Record<string, { icon: typeof Clock; color: string; bg: string }> = {
  pending: { icon: Clock, color: 'text-amber-600', bg: 'bg-amber-50' },
  processing: { icon: Loader2, color: 'text-blue-600', bg: 'bg-blue-50' },
  decided: { icon: CheckCircle, color: 'text-green-600', bg: 'bg-green-50' },
};

export default function ApplicationList() {
  const { data: applications, isLoading, error } = useQuery({
    queryKey: ['applications'],
    queryFn: () => listApplications(),
    refetchInterval: 5000,
  });

  if (isLoading) return <div className="p-8 text-center text-slate-500">Loading applications...</div>;
  if (error) return <div className="p-8 text-center text-red-500">Error loading applications</div>;
  if (!applications?.length) return <div className="p-8 text-center text-slate-400">No applications yet. Submit one to get started.</div>;

  return (
    <div className="overflow-x-auto">
      <table className="w-full text-sm">
        <thead>
          <tr className="border-b border-slate-200">
            <th className="text-left p-3 font-medium text-slate-600">Applicant</th>
            <th className="text-left p-3 font-medium text-slate-600">Loan Amount</th>
            <th className="text-left p-3 font-medium text-slate-600">Purpose</th>
            <th className="text-left p-3 font-medium text-slate-600">Credit Score</th>
            <th className="text-left p-3 font-medium text-slate-600">DTI</th>
            <th className="text-left p-3 font-medium text-slate-600">Status</th>
            <th className="text-left p-3 font-medium text-slate-600">Date</th>
          </tr>
        </thead>
        <tbody>
          {applications.map(app => {
            const status = statusConfig[app.status] || statusConfig.pending;
            const Icon = status.icon;
            return (
              <tr key={app.id} className="border-b border-slate-100 hover:bg-slate-50 transition-colors">
                <td className="p-3">
                  <Link to={`/application/${app.id}`} className="text-blue-600 hover:underline font-medium">
                    {app.applicant_name}
                  </Link>
                </td>
                <td className="p-3">${app.loan_amount.toLocaleString()}</td>
                <td className="p-3 capitalize">{app.loan_purpose}</td>
                <td className="p-3">{app.credit_score}</td>
                <td className="p-3">{(app.debt_to_income * 100).toFixed(1)}%</td>
                <td className="p-3">
                  <span className={`inline-flex items-center gap-1.5 px-2.5 py-1 rounded-full text-xs font-medium ${status.color} ${status.bg}`}>
                    <Icon className="w-3.5 h-3.5" />
                    {app.status}
                  </span>
                </td>
                <td className="p-3 text-slate-500">{new Date(app.created_at).toLocaleDateString()}</td>
              </tr>
            );
          })}
        </tbody>
      </table>
    </div>
  );
}
