import { useState } from 'react';
import { useMutation, useQueryClient } from '@tanstack/react-query';
import { createApplication } from '../api/client';
import type { ApplicationCreate } from '../api/types';
import { Plus } from 'lucide-react';

const defaultForm: ApplicationCreate = {
  applicant_name: '',
  ssn_last4: '',
  annual_income: 75000,
  employment_years: 5,
  credit_score: 700,
  debt_to_income: 0.3,
  loan_amount: 250000,
  loan_purpose: 'purchase',
  property_value: 350000,
  existing_debts: 22500,
  payment_history_delinquencies: 0,
};

export default function ApplicationForm({ onClose }: { onClose: () => void }) {
  const [form, setForm] = useState<ApplicationCreate>(defaultForm);
  const queryClient = useQueryClient();

  const mutation = useMutation({
    mutationFn: createApplication,
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['applications'] });
      onClose();
    },
  });

  const handleChange = (e: React.ChangeEvent<HTMLInputElement | HTMLSelectElement>) => {
    const { name, value, type } = e.target;
    setForm(prev => ({
      ...prev,
      [name]: type === 'number' ? parseFloat(value) : value,
    }));
  };

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    mutation.mutate(form);
  };

  const fields = [
    { name: 'applicant_name', label: 'Applicant Name', type: 'text' },
    { name: 'ssn_last4', label: 'SSN Last 4', type: 'text', maxLength: 4 },
    { name: 'annual_income', label: 'Annual Income ($)', type: 'number', step: 1000 },
    { name: 'employment_years', label: 'Employment Years', type: 'number', step: 0.5 },
    { name: 'credit_score', label: 'Credit Score (300-850)', type: 'number', min: 300, max: 850 },
    { name: 'debt_to_income', label: 'DTI Ratio (0-1)', type: 'number', step: 0.01, min: 0, max: 1 },
    { name: 'loan_amount', label: 'Loan Amount ($)', type: 'number', step: 1000 },
    { name: 'property_value', label: 'Property Value ($)', type: 'number', step: 1000 },
    { name: 'existing_debts', label: 'Existing Debts ($)', type: 'number', step: 500 },
    { name: 'payment_history_delinquencies', label: 'Delinquencies', type: 'number', min: 0 },
  ];

  return (
    <div className="fixed inset-0 bg-black/50 flex items-center justify-center z-50">
      <div className="bg-white rounded-xl shadow-2xl w-full max-w-2xl max-h-[90vh] overflow-auto">
        <div className="p-6 border-b">
          <h2 className="text-xl font-bold">New Loan Application</h2>
        </div>
        <form onSubmit={handleSubmit} className="p-6">
          <div className="grid grid-cols-2 gap-4">
            {fields.map(({ name, label, ...props }) => (
              <div key={name}>
                <label className="block text-sm font-medium text-slate-700 mb-1">{label}</label>
                <input
                  name={name}
                  value={(form as any)[name] ?? ''}
                  onChange={handleChange}
                  className="w-full px-3 py-2 border border-slate-300 rounded-lg text-sm focus:ring-2 focus:ring-blue-500 focus:border-blue-500 outline-none"
                  {...props}
                />
              </div>
            ))}
            <div>
              <label className="block text-sm font-medium text-slate-700 mb-1">Loan Purpose</label>
              <select
                name="loan_purpose"
                value={form.loan_purpose}
                onChange={handleChange}
                className="w-full px-3 py-2 border border-slate-300 rounded-lg text-sm focus:ring-2 focus:ring-blue-500 outline-none"
              >
                <option value="purchase">Purchase</option>
                <option value="refinance">Refinance</option>
                <option value="personal">Personal</option>
              </select>
            </div>
          </div>
          {mutation.error && (
            <p className="mt-4 text-red-600 text-sm">
              Error: {(mutation.error as Error).message}
            </p>
          )}
          <div className="mt-6 flex gap-3 justify-end">
            <button
              type="button"
              onClick={onClose}
              className="px-4 py-2 text-sm text-slate-700 border border-slate-300 rounded-lg hover:bg-slate-50"
            >
              Cancel
            </button>
            <button
              type="submit"
              disabled={mutation.isPending}
              className="px-4 py-2 text-sm text-white bg-blue-600 rounded-lg hover:bg-blue-700 disabled:opacity-50 flex items-center gap-2"
            >
              <Plus className="w-4 h-4" />
              {mutation.isPending ? 'Submitting...' : 'Submit Application'}
            </button>
          </div>
        </form>
      </div>
    </div>
  );
}
