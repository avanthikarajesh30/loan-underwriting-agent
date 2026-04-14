import axios from 'axios';
import type { LoanApplication, ApplicationCreate, Decision, AgentTrace, ModelStatus, LLMProvider } from './types';

const api = axios.create({ baseURL: '/' });

// Applications
export const createApplication = (data: ApplicationCreate) =>
  api.post<LoanApplication>('/api/applications/', data).then(r => r.data);

export const listApplications = (skip = 0, limit = 50) =>
  api.get<LoanApplication[]>('/api/applications/', { params: { skip, limit } }).then(r => r.data);

export const getApplication = (id: string) =>
  api.get<LoanApplication>(`/api/applications/${id}`).then(r => r.data);

export const triggerUnderwriting = (id: string, provider?: string) =>
  api.post(`/api/applications/${id}/underwrite`, null, { params: provider ? { provider } : {} }).then(r => r.data);

// Decisions
export const getDecision = (appId: string) =>
  api.get<Decision>(`/api/decisions/${appId}`).then(r => r.data);

export const getTraces = (appId: string) =>
  api.get<AgentTrace[]>(`/api/decisions/${appId}/traces`).then(r => r.data);

// Models
export const getModelStatus = () =>
  api.get<ModelStatus>('/api/models/').then(r => r.data);

export const reloadModels = () =>
  api.post('/api/models/reload').then(r => r.data);

export const getModelMetrics = (name: string) =>
  api.get(`/api/models/${name}/metrics`).then(r => r.data);

// LLM
export const getLLMProviders = () =>
  api.get<{ current: string; providers: LLMProvider[] }>('/api/models/llm-providers').then(r => r.data);

export const updateLLMProvider = (provider: string) =>
  api.patch('/api/models/llm-provider', null, { params: { provider } }).then(r => r.data);
