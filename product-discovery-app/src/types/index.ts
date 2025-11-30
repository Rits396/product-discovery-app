// User types
export interface User {
  id: number;
  email: string;
  name: string;
  role: 'user' | 'admin';
  is_active: boolean;
  created_at: string;
  updated_at: string;
}

export interface AuthTokens {
  access_token: string;
  refresh_token: string;
  token_type: string;
}

export interface LoginCredentials {
  email: string;
  password: string;
}

export interface RegisterData {
  email: string;
  name: string;
  password: string;
}

// Project types
export type ProductType = 'web_app' | 'mobile_app' | 'desktop_app' | 'api' | 'other';
export type ProjectStatus = 'draft' | 'requirements' | 'srs_generated' | 'design_in_progress' | 'completed';

export interface Project {
  id: number;
  user_id: number;
  project_name: string;
  description?: string;
  product_type: ProductType;
  target_users?: string;
  status: ProjectStatus;
  created_at: string;
  updated_at: string;
}

export interface ProjectCreate {
  project_name: string;
  description?: string;
  product_type: ProductType;
  target_users?: string;
}

export interface ProjectUpdate {
  project_name?: string;
  description?: string;
  product_type?: ProductType;
  target_users?: string;
  status?: ProjectStatus;
}

export interface ProjectList {
  projects: Project[];
  total: number;
}

// Requirement types
export type QuestionType = 'text' | 'multiple_choice' | 'checkbox';

export interface Requirement {
  id: number;
  project_id: number;
  question_key: string;
  question_text: string;
  question_type: QuestionType;
  options?: string[];
  answer?: string;
  category: string;
  order: number;
  created_at: string;
}

export interface RequirementAnswer {
  question_key: string;
  answer: string;
}

export interface GeneratedQuestions {
  questions: {
    question_key: string;
    question_text: string;
    question_type: QuestionType;
    options?: string[];
  }[];
  category: string;
}

// SRS types
export interface SRSDocument {
  id: number;
  project_id: number;
  title: string;
  version: string;
  content: SRSContent;
  raw_text?: string;
  created_at: string;
  updated_at: string;
}

export interface SRSContent {
  introduction: {
    purpose: string;
    scope: string;
    definitions?: string[];
    overview: string;
  };
  functional_requirements: FunctionalRequirement[];
  non_functional_requirements: NonFunctionalRequirement[];
  user_stories: UserStory[];
  acceptance_criteria?: string[];
  constraints?: string[];
  assumptions?: string[];
}

export interface FunctionalRequirement {
  id: string;
  title: string;
  description: string;
  priority: 'High' | 'Medium' | 'Low';
}

export interface NonFunctionalRequirement {
  id: string;
  title: string;
  description: string;
  category: string;
}

export interface UserStory {
  id: string;
  as_a: string;
  i_want: string;
  so_that: string;
  acceptance_criteria?: string[];
}

// Design types
export interface WireframeElement {
  id: string;
  type: string;
  label?: string;
  x: number;
  y: number;
  width: number;
  height: number;
  properties?: Record<string, any>;
}

export interface WireframeData {
  width: number;
  height: number;
  elements: WireframeElement[];
  background_color?: string;
}

export interface Wireframe {
  id: number;
  project_id: number;
  screen_name: string;
  description?: string;
  wireframe_data: WireframeData;
  svg_content?: string;
  image_url?: string;
  order: number;
  created_at: string;
}

export interface FlowNode {
  id: string;
  type: 'start' | 'end' | 'screen' | 'decision' | 'action';
  label: string;
  x: number;
  y: number;
  properties?: Record<string, any>;
}

export interface FlowEdge {
  id: string;
  source: string;
  target: string;
  label?: string;
  type?: string;
}

export interface UserFlowData {
  nodes: FlowNode[];
  edges: FlowEdge[];
}

export interface UserFlow {
  id: number;
  project_id: number;
  flow_name: string;
  description?: string;
  flow_data: UserFlowData;
  svg_content?: string;
  image_url?: string;
  created_at: string;
}

export interface PrototypeScreen {
  id: string;
  name: string;
  wireframe_id?: number;
  elements: WireframeElement[];
  interactions: {
    element_id: string;
    trigger: string;
    action: string;
    target?: string;
  }[];
}

export interface PrototypeData {
  screens: PrototypeScreen[];
  start_screen: string;
  theme?: {
    mode: string;
    primary_color: string;
    background: string;
    text: string;
  };
  settings?: {
    animations: boolean;
    transition_duration: number;
  };
}

export interface Prototype {
  id: number;
  project_id: number;
  name: string;
  prototype_data: PrototypeData;
  html_content?: string;
  preview_url?: string;
  created_at: string;
  updated_at: string;
}

// AI Suggestion types
export interface AISuggestion {
  type: 'improvement' | 'missing' | 'warning';
  category: string;
  message: string;
  priority: 'high' | 'medium' | 'low';
}

export interface AISuggestionsResponse {
  suggestions: AISuggestion[];
  quality_score?: number;
}

// API Response types
export interface ApiError {
  detail: string;
}

// Store types
export interface AuthState {
  user: User | null;
  tokens: AuthTokens | null;
  isAuthenticated: boolean;
  isLoading: boolean;
  login: (credentials: LoginCredentials) => Promise<void>;
  register: (data: RegisterData) => Promise<void>;
  logout: () => void;
  loadUser: () => Promise<void>;
}

export interface ProjectState {
  projects: Project[];
  currentProject: Project | null;
  isLoading: boolean;
  error: string | null;
  fetchProjects: () => Promise<void>;
  fetchProject: (id: number) => Promise<void>;
  createProject: (data: ProjectCreate) => Promise<Project>;
  updateProject: (id: number, data: ProjectUpdate) => Promise<void>;
  deleteProject: (id: number) => Promise<void>;
}

