import api, { AI_TIMEOUT } from './api';
import {
  Project,
  ProjectCreate,
  ProjectUpdate,
  ProjectList,
  Requirement,
  RequirementAnswer,
  GeneratedQuestions,
  SRSDocument,
  Wireframe,
  UserFlow,
  Prototype,
  AISuggestionsResponse,
} from '../types';

export const projectService = {
  // Project CRUD
  async getProjects(skip = 0, limit = 20): Promise<ProjectList> {
    const response = await api.get<ProjectList>('/api/projects', {
      params: { skip, limit },
    });
    return response.data;
  },

  async getProject(id: number): Promise<Project> {
    const response = await api.get<Project>(`/api/projects/${id}`);
    return response.data;
  },

  async createProject(data: ProjectCreate): Promise<Project> {
    const response = await api.post<Project>('/api/projects', data);
    return response.data;
  },

  async updateProject(id: number, data: ProjectUpdate): Promise<Project> {
    const response = await api.put<Project>(`/api/projects/${id}`, data);
    return response.data;
  },

  async deleteProject(id: number): Promise<void> {
    await api.delete(`/api/projects/${id}`);
  },

  async duplicateProject(id: number): Promise<Project> {
    const response = await api.post<Project>(`/api/projects/${id}/duplicate`);
    return response.data;
  },

  // Requirements
  async getRequirements(projectId: number, category?: string): Promise<Requirement[]> {
    const response = await api.get<Requirement[]>(
      `/api/projects/${projectId}/requirements`,
      { params: { category } }
    );
    return response.data;
  },

  async generateQuestions(projectId: number, category = 'general'): Promise<GeneratedQuestions> {
    const response = await api.post<GeneratedQuestions>(
      `/api/projects/${projectId}/requirements/generate`,
      null,
      { params: { category }, timeout: AI_TIMEOUT }
    );
    return response.data;
  },

  async submitAnswers(projectId: number, answers: RequirementAnswer[]): Promise<void> {
    await api.post(`/api/projects/${projectId}/requirements/answers`, { answers });
  },

  async getCategories(projectId: number): Promise<{ categories: string[]; available_categories: string[] }> {
    const response = await api.get(`/api/projects/${projectId}/requirements/categories/list`);
    return response.data;
  },

  // SRS
  async generateSRS(projectId: number, regenerate = false): Promise<SRSDocument> {
    const response = await api.post<SRSDocument>(
      `/api/projects/${projectId}/srs/generate`,
      { regenerate },
      { timeout: AI_TIMEOUT }
    );
    return response.data;
  },

  async getSRS(projectId: number): Promise<SRSDocument> {
    const response = await api.get<SRSDocument>(`/api/projects/${projectId}/srs`);
    return response.data;
  },

  async exportSRS(projectId: number, format: 'pdf' | 'docx' | 'md'): Promise<Blob> {
    const response = await api.get(`/api/projects/${projectId}/srs/export`, {
      params: { format },
      responseType: 'blob',
    });
    return response.data;
  },

  // Wireframes
  async generateWireframes(
    projectId: number,
    options?: { screens?: string[]; style?: string }
  ): Promise<Wireframe[]> {
    const response = await api.post<Wireframe[]>(
      `/api/projects/${projectId}/wireframes/generate`,
      options || {},
      { timeout: AI_TIMEOUT }
    );
    return response.data;
  },

  async getWireframes(projectId: number): Promise<Wireframe[]> {
    const response = await api.get<Wireframe[]>(`/api/projects/${projectId}/wireframes`);
    return response.data;
  },

  async getWireframe(projectId: number, wireframeId: number): Promise<Wireframe> {
    const response = await api.get<Wireframe>(
      `/api/projects/${projectId}/wireframes/${wireframeId}`
    );
    return response.data;
  },

  // User Flows
  async generateUserFlows(projectId: number, flowType = 'main'): Promise<UserFlow[]> {
    const response = await api.post<UserFlow[]>(
      `/api/projects/${projectId}/flows/generate`,
      { flow_type: flowType },
      { timeout: AI_TIMEOUT }
    );
    return response.data;
  },

  async getUserFlows(projectId: number): Promise<UserFlow[]> {
    const response = await api.get<UserFlow[]>(`/api/projects/${projectId}/flows`);
    return response.data;
  },

  // Prototype
  async generatePrototype(
    projectId: number,
    options?: { include_animations?: boolean; theme?: string }
  ): Promise<Prototype> {
    const response = await api.post<Prototype>(
      `/api/projects/${projectId}/prototype/generate`,
      options || {},
      { timeout: AI_TIMEOUT }
    );
    return response.data;
  },

  async getPrototype(projectId: number): Promise<Prototype> {
    const response = await api.get<Prototype>(`/api/projects/${projectId}/prototype`);
    return response.data;
  },

  async getPrototypePreview(projectId: number): Promise<string> {
    const response = await api.get(`/api/projects/${projectId}/prototype/preview`, {
      responseType: 'text',
    });
    return response.data;
  },

  // AI Suggestions
  async getSuggestions(projectId: number): Promise<AISuggestionsResponse> {
    const response = await api.get<AISuggestionsResponse>(
      `/api/projects/${projectId}/suggestions`,
      { timeout: AI_TIMEOUT }
    );
    return response.data;
  },
};

