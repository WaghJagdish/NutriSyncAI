/**
 * NutriSync AI — Typed API Client
 * Base URL is read from EXPO_PUBLIC_API_BASE_URL (never hardcoded).
 */

import axios, { AxiosInstance, AxiosResponse } from 'axios';

const BASE_URL = process.env.EXPO_PUBLIC_API_BASE_URL ?? 'http://localhost:8000/api/v1';

// Max 2000ms per the plan's 5-Second Interaction Rule
const api: AxiosInstance = axios.create({
  baseURL: BASE_URL,
  timeout: 2000,
  headers: { 'Content-Type': 'application/json' },
});

// ── Types ────────────────────────────────────────────────────────────────────

export interface FoodItem {
  id: string;
  name: string;
  regional_names: string[];
  source: string;
  calories: number | null;
  protein_g: number | null;
  carbs_g: number | null;
  fats_g: number | null;
  fiber_g: number | null;
  sugar_g: number | null;
  barcode: string | null;
}

export interface FoodSearchResult {
  items: FoodItem[];
  total: number;
  query: string;
}

export interface MetabolicState {
  id: string;
  user_id: string;
  hrv: number | null;
  sleep_score: number | null;
  steps: number | null;
  glucose: number | null;
  baseline_tag: 'optimal' | 'recovery' | 'fatigued' | 'fasted' | null;
  synced_at: string;
}

export interface MealLog {
  id: string;
  user_id: string;
  food_id: string;
  quantity_g: number;
  context_location: string | null;
  actual_impact: string | null;
  predicted_impact: Record<string, unknown>;
  logged_at: string;
}

export interface Nudge {
  message: string;
  recommended_food_ids: string[];
  urgency_level: 'low' | 'medium' | 'high';
  trigger: string;
}

export interface ScanResult {
  candidates: FoodItem[];
  confidence: number;
  method: 'ocr' | 'barcode' | 'hybrid';
}

// ── Health ───────────────────────────────────────────────────────────────────

export const healthCheck = () =>
  api.get<{ status: string }>('/health');

// ── Food ─────────────────────────────────────────────────────────────────────

export const searchFood = (q: string, limit = 10) =>
  api.get<FoodSearchResult>('/food/search', { params: { q, limit } });

export const getFoodById = (foodId: string) =>
  api.get<FoodItem>(`/food/${foodId}`);

// ── Meals ─────────────────────────────────────────────────────────────────────

export const logMeal = (payload: {
  user_id: string;
  food_id: string;
  quantity_g?: number;
  context_location?: string;
}) => api.post<MealLog>('/meals/', payload);

export const getMealHistory = (userId: string, limit = 20) =>
  api.get<MealLog[]>(`/meals/${userId}`, { params: { limit } });

export const submitVibeCheck = (mealId: string, actual_impact: string) =>
  api.patch<MealLog>(`/meals/${mealId}/vibe`, null, {
    params: { actual_impact },
  });

// ── Bio-Context ───────────────────────────────────────────────────────────────

export const getMetabolicState = (userId: string) =>
  api.get<MetabolicState>(`/bio/state/${userId}`);

export const triggerHealthSync = (userId: string, accessToken: string) =>
  api.post<MetabolicState>(`/bio/sync/${userId}`, null, {
    params: { access_token: accessToken },
  });

// ── Vision ────────────────────────────────────────────────────────────────────

export const scanImage = (image_base64: string) =>
  api.post<ScanResult>('/vision/scan', { image_base64 });

export const scanBarcode = (barcode: string) =>
  api.post<ScanResult>('/vision/scan', { barcode });

// ── Nudge ─────────────────────────────────────────────────────────────────────

export const evaluateNudge = (payload: {
  user_id: string;
  time_of_day?: string;
  location_context?: string;
  metabolic_state?: Partial<MetabolicState>;
}) => api.post<Nudge>('/nudge/evaluate', payload);

export default api;
