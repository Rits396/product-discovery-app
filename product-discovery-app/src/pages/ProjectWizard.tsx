import React, { useState, useEffect } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import {
  Box,
  Container,
  Typography,
  Stepper,
  Step,
  StepLabel,
  StepButton,
  Card,
  CardContent,
  Button,
  TextField,
  FormControl,
  FormLabel,
  RadioGroup,
  FormControlLabel,
  Radio,
  Checkbox,
  FormGroup,
  CircularProgress,
  Alert,
  Chip,
  Grid,
  IconButton,
  Tabs,
  Tab,
  Dialog,
  DialogTitle,
  DialogContent,
  DialogActions,
  Select,
  MenuItem,
  InputLabel,
  LinearProgress,
} from '@mui/material';
import {
  ArrowBack,
  ArrowForward,
  AutoAwesome,
  Description,
  Dashboard,
  AccountTree,
  TouchApp,
  Download,
  Refresh,
  Lightbulb,
  CheckCircle,
  Warning,
  Error as ErrorIcon,
} from '@mui/icons-material';
import { motion, AnimatePresence } from 'framer-motion';
import { projectService } from '../services/project.service';
import {
  Project,
  Requirement,
  RequirementAnswer,
  SRSDocument,
  Wireframe,
  UserFlow,
  Prototype,
  AISuggestion,
} from '../types';

const steps = [
  { label: 'Project Info', icon: <Description /> },
  { label: 'Requirements', icon: <AutoAwesome /> },
  { label: 'SRS Document', icon: <Description /> },
  { label: 'Wireframes', icon: <Dashboard /> },
  { label: 'User Flows', icon: <AccountTree /> },
  { label: 'Prototype', icon: <TouchApp /> },
];

const categories = [
  { key: 'general', label: 'General' },
  { key: 'functional', label: 'Functional' },
  { key: 'non_functional', label: 'Non-Functional' },
  { key: 'user_stories', label: 'User Stories' },
  { key: 'constraints', label: 'Constraints' },
  { key: 'technical', label: 'Technical' },
];

const ProjectWizard: React.FC = () => {
  const { id } = useParams<{ id: string }>();
  const navigate = useNavigate();
  const projectId = parseInt(id || '0');

  const [activeStep, setActiveStep] = useState(0);
  const [project, setProject] = useState<Project | null>(null);
  const [loading, setLoading] = useState(true);
  const [generating, setGenerating] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [success, setSuccess] = useState<string | null>(null);

  // Requirements state
  const [requirements, setRequirements] = useState<Requirement[]>([]);
  const [answers, setAnswers] = useState<Record<string, string>>({});
  const [activeCategory, setActiveCategory] = useState('general');

  // Design state
  const [srs, setSrs] = useState<SRSDocument | null>(null);
  const [wireframes, setWireframes] = useState<Wireframe[]>([]);
  const [flows, setFlows] = useState<UserFlow[]>([]);
  const [prototype, setPrototype] = useState<Prototype | null>(null);
  const [suggestions, setSuggestions] = useState<AISuggestion[]>([]);

  // Preview state
  const [selectedWireframe, setSelectedWireframe] = useState<Wireframe | null>(null);
  const [previewDialogOpen, setPreviewDialogOpen] = useState(false);

  useEffect(() => {
    loadProject();
  }, [projectId]);

  const loadProject = async () => {
    try {
      setLoading(true);
      const projectData = await projectService.getProject(projectId);
      setProject(projectData);

      // Load existing data based on status
      const [reqs, srsData, wfs, flowsData, proto] = await Promise.all([
        projectService.getRequirements(projectId).catch(() => []),
        projectService.getSRS(projectId).catch(() => null),
        projectService.getWireframes(projectId).catch(() => []),
        projectService.getUserFlows(projectId).catch(() => []),
        projectService.getPrototype(projectId).catch(() => null),
      ]);

      setRequirements(reqs);
      setSrs(srsData);
      setWireframes(wfs);
      setFlows(flowsData);
      setPrototype(proto);

      // Set initial answers from requirements
      const initialAnswers: Record<string, string> = {};
      reqs.forEach(r => {
        if (r.answer) initialAnswers[r.question_key] = r.answer;
      });
      setAnswers(initialAnswers);

      // Determine step based on status
      const statusStepMap: Record<string, number> = {
        draft: 0,
        requirements: 1,
        srs_generated: 2,
        design_in_progress: 3,
        completed: 5,
      };
      setActiveStep(statusStepMap[projectData.status] || 0);
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Failed to load project');
    } finally {
      setLoading(false);
    }
  };

  const handleGenerateQuestions = async () => {
    try {
      setGenerating(true);
      await projectService.generateQuestions(projectId, activeCategory);
      const reqs = await projectService.getRequirements(projectId);
      setRequirements(reqs);
      setSuccess('Questions generated successfully!');
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Failed to generate questions');
    } finally {
      setGenerating(false);
    }
  };

  const handleSubmitAnswers = async () => {
    try {
      setGenerating(true);
      const answersList: RequirementAnswer[] = Object.entries(answers).map(([key, value]) => ({
        question_key: key,
        answer: value,
      }));
      await projectService.submitAnswers(projectId, answersList);
      setSuccess('Answers saved successfully!');
      
      // Move to next step if all categories have answers
      const answeredCount = Object.keys(answers).length;
      if (answeredCount >= requirements.length * 0.5) {
        setActiveStep(2);
      }
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Failed to save answers');
    } finally {
      setGenerating(false);
    }
  };

  const handleGenerateSRS = async () => {
    try {
      setGenerating(true);
      const srsData = await projectService.generateSRS(projectId, srs !== null);
      setSrs(srsData);
      setSuccess('SRS document generated!');
      setActiveStep(3);
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Failed to generate SRS');
    } finally {
      setGenerating(false);
    }
  };

  const handleExportSRS = async (format: 'pdf' | 'docx' | 'md') => {
    try {
      const blob = await projectService.exportSRS(projectId, format);
      const url = window.URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = `SRS_${project?.project_name}.${format}`;
      a.click();
      window.URL.revokeObjectURL(url);
    } catch (err: any) {
      setError('Failed to export SRS');
    }
  };

  const handleGenerateWireframes = async () => {
    try {
      setGenerating(true);
      const wfs = await projectService.generateWireframes(projectId);
      setWireframes(wfs);
      setSuccess('Wireframes generated!');
      setActiveStep(4);
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Failed to generate wireframes');
    } finally {
      setGenerating(false);
    }
  };

  const handleGenerateFlows = async () => {
    try {
      setGenerating(true);
      const flowsData = await projectService.generateUserFlows(projectId);
      setFlows(flowsData);
      setSuccess('User flows generated!');
      setActiveStep(5);
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Failed to generate user flows');
    } finally {
      setGenerating(false);
    }
  };

  const handleGeneratePrototype = async () => {
    try {
      setGenerating(true);
      const proto = await projectService.generatePrototype(projectId);
      setPrototype(proto);
      setSuccess('Prototype generated! Your project is complete.');
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Failed to generate prototype');
    } finally {
      setGenerating(false);
    }
  };

  const handleGetSuggestions = async () => {
    try {
      const result = await projectService.getSuggestions(projectId);
      setSuggestions(result.suggestions);
    } catch (err) {
      // Silently fail
    }
  };

  const categoryRequirements = requirements.filter(r => r.category === activeCategory);

  const renderStepContent = () => {
    switch (activeStep) {
      case 0:
        return renderProjectInfo();
      case 1:
        return renderRequirements();
      case 2:
        return renderSRS();
      case 3:
        return renderWireframes();
      case 4:
        return renderFlows();
      case 5:
        return renderPrototype();
      default:
        return null;
    }
  };

  const renderProjectInfo = () => (
    <Card sx={{ background: 'rgba(255,255,255,0.03)', border: '1px solid rgba(255,255,255,0.08)', borderRadius: 3 }}>
      <CardContent sx={{ p: 4 }}>
        <Typography variant="h5" sx={{ color: '#fff', mb: 3, fontWeight: 600 }}>
          Project Overview
        </Typography>
        <Grid container spacing={3}>
          <Grid item xs={12} md={6}>
            <Typography sx={{ color: 'rgba(255,255,255,0.5)', mb: 1 }}>Project Name</Typography>
            <Typography variant="h6" sx={{ color: '#fff' }}>{project?.project_name}</Typography>
          </Grid>
          <Grid item xs={12} md={6}>
            <Typography sx={{ color: 'rgba(255,255,255,0.5)', mb: 1 }}>Product Type</Typography>
            <Chip
              label={project?.product_type.replace('_', ' ').toUpperCase()}
              sx={{ background: 'rgba(168,85,247,0.2)', color: '#a855f7' }}
            />
          </Grid>
          <Grid item xs={12}>
            <Typography sx={{ color: 'rgba(255,255,255,0.5)', mb: 1 }}>Description</Typography>
            <Typography sx={{ color: '#fff' }}>{project?.description || 'No description'}</Typography>
          </Grid>
          <Grid item xs={12}>
            <Typography sx={{ color: 'rgba(255,255,255,0.5)', mb: 1 }}>Target Users</Typography>
            <Typography sx={{ color: '#fff' }}>{project?.target_users || 'Not specified'}</Typography>
          </Grid>
        </Grid>
        <Box sx={{ mt: 4, display: 'flex', justifyContent: 'flex-end' }}>
          <Button
            variant="contained"
            endIcon={<ArrowForward />}
            onClick={() => setActiveStep(1)}
            sx={{ background: 'linear-gradient(135deg, #a855f7 0%, #6366f1 100%)', textTransform: 'none' }}
          >
            Start Requirements Gathering
          </Button>
        </Box>
      </CardContent>
    </Card>
  );

  const renderRequirements = () => (
    <Box>
      <Card sx={{ background: 'rgba(255,255,255,0.03)', border: '1px solid rgba(255,255,255,0.08)', borderRadius: 3, mb: 3 }}>
        <CardContent>
          <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', mb: 3 }}>
            <Typography variant="h5" sx={{ color: '#fff', fontWeight: 600 }}>
              Requirements Gathering
            </Typography>
            <Button
              variant="outlined"
              startIcon={<Lightbulb />}
              onClick={handleGetSuggestions}
              sx={{ borderColor: 'rgba(255,255,255,0.3)', color: '#fff' }}
            >
              Get Suggestions
            </Button>
          </Box>

          <Tabs
            value={activeCategory}
            onChange={(_, v) => setActiveCategory(v)}
            variant="scrollable"
            scrollButtons="auto"
            sx={{
              mb: 3,
              '& .MuiTab-root': { color: 'rgba(255,255,255,0.5)', textTransform: 'none' },
              '& .Mui-selected': { color: '#a855f7' },
              '& .MuiTabs-indicator': { backgroundColor: '#a855f7' },
            }}
          >
            {categories.map(cat => (
              <Tab
                key={cat.key}
                value={cat.key}
                label={
                  <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
                    {cat.label}
                    <Chip
                      size="small"
                      label={requirements.filter(r => r.category === cat.key).length}
                      sx={{ background: 'rgba(255,255,255,0.1)', color: '#fff', height: 20 }}
                    />
                  </Box>
                }
              />
            ))}
          </Tabs>

          {categoryRequirements.length === 0 ? (
            <Box sx={{ textAlign: 'center', py: 4 }}>
              <AutoAwesome sx={{ fontSize: 48, color: 'rgba(255,255,255,0.2)', mb: 2 }} />
              <Typography sx={{ color: 'rgba(255,255,255,0.5)', mb: 2 }}>
                No questions for this category yet
              </Typography>
              <Button
                variant="contained"
                startIcon={generating ? <CircularProgress size={20} /> : <AutoAwesome />}
                onClick={handleGenerateQuestions}
                disabled={generating}
                sx={{ background: 'linear-gradient(135deg, #a855f7 0%, #6366f1 100%)', textTransform: 'none' }}
              >
                Generate AI Questions
              </Button>
            </Box>
          ) : (
            <Box>
              {categoryRequirements.map((req, index) => (
                <motion.div
                  key={req.id}
                  initial={{ opacity: 0, x: -20 }}
                  animate={{ opacity: 1, x: 0 }}
                  transition={{ delay: index * 0.05 }}
                >
                  <Box sx={{ mb: 3, p: 3, background: 'rgba(255,255,255,0.02)', borderRadius: 2 }}>
                    <Typography sx={{ color: '#fff', mb: 2, fontWeight: 500 }}>
                      {index + 1}. {req.question_text}
                    </Typography>
                    
                    {req.question_type === 'text' && (
                      <TextField
                        fullWidth
                        multiline
                        rows={2}
                        value={answers[req.question_key] || ''}
                        onChange={(e) => setAnswers({ ...answers, [req.question_key]: e.target.value })}
                        placeholder="Type your answer..."
                      />
                    )}
                    
                    {req.question_type === 'multiple_choice' && req.options && (
                      <RadioGroup
                        value={answers[req.question_key] || ''}
                        onChange={(e) => setAnswers({ ...answers, [req.question_key]: e.target.value })}
                      >
                        {req.options.map((option) => (
                          <FormControlLabel
                            key={option}
                            value={option}
                            control={<Radio sx={{ color: '#a855f7' }} />}
                            label={<Typography sx={{ color: 'rgba(255,255,255,0.8)' }}>{option}</Typography>}
                          />
                        ))}
                      </RadioGroup>
                    )}
                    
                    {req.question_type === 'checkbox' && req.options && (
                      <FormGroup>
                        {req.options.map((option) => (
                          <FormControlLabel
                            key={option}
                            control={
                              <Checkbox
                                checked={(answers[req.question_key] || '').includes(option)}
                                onChange={(e) => {
                                  const current = answers[req.question_key]?.split(',').filter(Boolean) || [];
                                  if (e.target.checked) {
                                    setAnswers({ ...answers, [req.question_key]: [...current, option].join(',') });
                                  } else {
                                    setAnswers({ ...answers, [req.question_key]: current.filter(o => o !== option).join(',') });
                                  }
                                }}
                                sx={{ color: '#a855f7' }}
                              />
                            }
                            label={<Typography sx={{ color: 'rgba(255,255,255,0.8)' }}>{option}</Typography>}
                          />
                        ))}
                      </FormGroup>
                    )}
                  </Box>
                </motion.div>
              ))}

              <Box sx={{ display: 'flex', gap: 2, justifyContent: 'flex-end', mt: 3 }}>
                <Button
                  startIcon={<AutoAwesome />}
                  onClick={handleGenerateQuestions}
                  disabled={generating}
                  sx={{ color: '#a855f7', textTransform: 'none' }}
                >
                  Generate More Questions
                </Button>
                <Button
                  variant="contained"
                  onClick={handleSubmitAnswers}
                  disabled={generating}
                  sx={{ background: 'linear-gradient(135deg, #a855f7 0%, #6366f1 100%)', textTransform: 'none' }}
                >
                  Save Answers & Continue
                </Button>
              </Box>
            </Box>
          )}
        </CardContent>
      </Card>

      {suggestions.length > 0 && (
        <Card sx={{ background: 'rgba(255,255,255,0.03)', border: '1px solid rgba(255,255,255,0.08)', borderRadius: 3 }}>
          <CardContent>
            <Typography variant="h6" sx={{ color: '#fff', mb: 2 }}>
              <Lightbulb sx={{ mr: 1, verticalAlign: 'middle' }} />
              AI Suggestions
            </Typography>
            {suggestions.map((s, i) => (
              <Box key={i} sx={{ display: 'flex', alignItems: 'flex-start', gap: 2, mb: 2, p: 2, background: 'rgba(255,255,255,0.02)', borderRadius: 2 }}>
                {s.type === 'warning' && <Warning sx={{ color: '#f59e0b' }} />}
                {s.type === 'missing' && <ErrorIcon sx={{ color: '#ef4444' }} />}
                {s.type === 'improvement' && <CheckCircle sx={{ color: '#10b981' }} />}
                <Box>
                  <Typography sx={{ color: '#fff' }}>{s.message}</Typography>
                  <Chip size="small" label={s.priority} sx={{ mt: 1, background: 'rgba(255,255,255,0.1)', color: '#fff' }} />
                </Box>
              </Box>
            ))}
          </CardContent>
        </Card>
      )}
    </Box>
  );

  const renderSRS = () => (
    <Card sx={{ background: 'rgba(255,255,255,0.03)', border: '1px solid rgba(255,255,255,0.08)', borderRadius: 3 }}>
      <CardContent sx={{ p: 4 }}>
        <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', mb: 3 }}>
          <Typography variant="h5" sx={{ color: '#fff', fontWeight: 600 }}>
            Software Requirements Specification
          </Typography>
          <Box sx={{ display: 'flex', gap: 1 }}>
            {srs && (
              <>
                <Button
                  size="small"
                  startIcon={<Download />}
                  onClick={() => handleExportSRS('pdf')}
                  sx={{ color: '#fff', textTransform: 'none' }}
                >
                  PDF
                </Button>
                <Button
                  size="small"
                  startIcon={<Download />}
                  onClick={() => handleExportSRS('docx')}
                  sx={{ color: '#fff', textTransform: 'none' }}
                >
                  Word
                </Button>
              </>
            )}
          </Box>
        </Box>

        {!srs ? (
          <Box sx={{ textAlign: 'center', py: 6 }}>
            <Description sx={{ fontSize: 64, color: 'rgba(255,255,255,0.2)', mb: 2 }} />
            <Typography sx={{ color: 'rgba(255,255,255,0.5)', mb: 3 }}>
              Generate a comprehensive SRS document from your requirements
            </Typography>
            <Button
              variant="contained"
              startIcon={generating ? <CircularProgress size={20} /> : <AutoAwesome />}
              onClick={handleGenerateSRS}
              disabled={generating}
              sx={{ background: 'linear-gradient(135deg, #a855f7 0%, #6366f1 100%)', textTransform: 'none', px: 4 }}
            >
              Generate SRS Document
            </Button>
          </Box>
        ) : (
          <Box>
            <Box sx={{ mb: 3 }}>
              <Typography variant="h6" sx={{ color: '#a855f7', mb: 2 }}>Introduction</Typography>
              <Typography sx={{ color: 'rgba(255,255,255,0.8)', mb: 1 }}>
                <strong>Purpose:</strong> {srs.content.introduction.purpose}
              </Typography>
              <Typography sx={{ color: 'rgba(255,255,255,0.8)', mb: 1 }}>
                <strong>Scope:</strong> {srs.content.introduction.scope}
              </Typography>
              <Typography sx={{ color: 'rgba(255,255,255,0.8)' }}>
                <strong>Overview:</strong> {srs.content.introduction.overview}
              </Typography>
            </Box>

            {srs.content.functional_requirements.length > 0 && (
              <Box sx={{ mb: 3 }}>
                <Typography variant="h6" sx={{ color: '#a855f7', mb: 2 }}>Functional Requirements</Typography>
                {srs.content.functional_requirements.map((req, i) => (
                  <Box key={i} sx={{ mb: 2, p: 2, background: 'rgba(255,255,255,0.02)', borderRadius: 2 }}>
                    <Typography sx={{ color: '#fff', fontWeight: 600 }}>{req.id}: {req.title}</Typography>
                    <Typography sx={{ color: 'rgba(255,255,255,0.7)' }}>{req.description}</Typography>
                    <Chip size="small" label={req.priority} sx={{ mt: 1, background: 'rgba(168,85,247,0.2)', color: '#a855f7' }} />
                  </Box>
                ))}
              </Box>
            )}

            {srs.content.user_stories.length > 0 && (
              <Box sx={{ mb: 3 }}>
                <Typography variant="h6" sx={{ color: '#a855f7', mb: 2 }}>User Stories</Typography>
                {srs.content.user_stories.map((story, i) => (
                  <Box key={i} sx={{ mb: 2, p: 2, background: 'rgba(255,255,255,0.02)', borderRadius: 2 }}>
                    <Typography sx={{ color: '#fff' }}>
                      <strong>{story.id}:</strong> As a {story.as_a}, I want {story.i_want}, so that {story.so_that}
                    </Typography>
                  </Box>
                ))}
              </Box>
            )}

            <Box sx={{ display: 'flex', gap: 2, justifyContent: 'flex-end', mt: 4 }}>
              <Button
                startIcon={<Refresh />}
                onClick={handleGenerateSRS}
                disabled={generating}
                sx={{ color: '#a855f7', textTransform: 'none' }}
              >
                Regenerate
              </Button>
              <Button
                variant="contained"
                endIcon={<ArrowForward />}
                onClick={() => setActiveStep(3)}
                sx={{ background: 'linear-gradient(135deg, #a855f7 0%, #6366f1 100%)', textTransform: 'none' }}
              >
                Generate Wireframes
              </Button>
            </Box>
          </Box>
        )}
      </CardContent>
    </Card>
  );

  const renderWireframes = () => (
    <Card sx={{ background: 'rgba(255,255,255,0.03)', border: '1px solid rgba(255,255,255,0.08)', borderRadius: 3 }}>
      <CardContent sx={{ p: 4 }}>
        <Typography variant="h5" sx={{ color: '#fff', mb: 3, fontWeight: 600 }}>
          Wireframes
        </Typography>

        {wireframes.length === 0 ? (
          <Box sx={{ textAlign: 'center', py: 6 }}>
            <Dashboard sx={{ fontSize: 64, color: 'rgba(255,255,255,0.2)', mb: 2 }} />
            <Typography sx={{ color: 'rgba(255,255,255,0.5)', mb: 3 }}>
              Generate wireframes based on your requirements and SRS
            </Typography>
            <Button
              variant="contained"
              startIcon={generating ? <CircularProgress size={20} /> : <AutoAwesome />}
              onClick={handleGenerateWireframes}
              disabled={generating}
              sx={{ background: 'linear-gradient(135deg, #a855f7 0%, #6366f1 100%)', textTransform: 'none', px: 4 }}
            >
              Generate Wireframes
            </Button>
          </Box>
        ) : (
          <Box>
            <Grid container spacing={3}>
              {wireframes.map((wf, i) => (
                <Grid item xs={12} sm={6} md={4} key={wf.id}>
                  <motion.div
                    initial={{ opacity: 0, scale: 0.9 }}
                    animate={{ opacity: 1, scale: 1 }}
                    transition={{ delay: i * 0.1 }}
                  >
                    <Card
                      sx={{
                        background: 'rgba(255,255,255,0.02)',
                        border: '1px solid rgba(255,255,255,0.08)',
                        cursor: 'pointer',
                        transition: 'all 0.3s',
                        '&:hover': { borderColor: '#a855f7', transform: 'scale(1.02)' },
                      }}
                      onClick={() => {
                        setSelectedWireframe(wf);
                        setPreviewDialogOpen(true);
                      }}
                    >
                      <Box
                        sx={{
                          height: 200,
                          background: '#fff',
                          display: 'flex',
                          alignItems: 'center',
                          justifyContent: 'center',
                        }}
                        dangerouslySetInnerHTML={{ __html: wf.svg_content || '' }}
                      />
                      <CardContent>
                        <Typography sx={{ color: '#fff', fontWeight: 600 }}>{wf.screen_name}</Typography>
                        <Typography sx={{ color: 'rgba(255,255,255,0.5)', fontSize: '0.875rem' }}>
                          {wf.description || 'No description'}
                        </Typography>
                      </CardContent>
                    </Card>
                  </motion.div>
                </Grid>
              ))}
            </Grid>

            <Box sx={{ display: 'flex', gap: 2, justifyContent: 'flex-end', mt: 4 }}>
              <Button
                startIcon={<Refresh />}
                onClick={handleGenerateWireframes}
                disabled={generating}
                sx={{ color: '#a855f7', textTransform: 'none' }}
              >
                Regenerate
              </Button>
              <Button
                variant="contained"
                endIcon={<ArrowForward />}
                onClick={() => setActiveStep(4)}
                sx={{ background: 'linear-gradient(135deg, #a855f7 0%, #6366f1 100%)', textTransform: 'none' }}
              >
                Generate User Flows
              </Button>
            </Box>
          </Box>
        )}
      </CardContent>
    </Card>
  );

  const renderFlows = () => (
    <Card sx={{ background: 'rgba(255,255,255,0.03)', border: '1px solid rgba(255,255,255,0.08)', borderRadius: 3 }}>
      <CardContent sx={{ p: 4 }}>
        <Typography variant="h5" sx={{ color: '#fff', mb: 3, fontWeight: 600 }}>
          User Flows
        </Typography>

        {flows.length === 0 ? (
          <Box sx={{ textAlign: 'center', py: 6 }}>
            <AccountTree sx={{ fontSize: 64, color: 'rgba(255,255,255,0.2)', mb: 2 }} />
            <Typography sx={{ color: 'rgba(255,255,255,0.5)', mb: 3 }}>
              Generate user flow diagrams showing navigation between screens
            </Typography>
            <Button
              variant="contained"
              startIcon={generating ? <CircularProgress size={20} /> : <AutoAwesome />}
              onClick={handleGenerateFlows}
              disabled={generating}
              sx={{ background: 'linear-gradient(135deg, #a855f7 0%, #6366f1 100%)', textTransform: 'none', px: 4 }}
            >
              Generate User Flows
            </Button>
          </Box>
        ) : (
          <Box>
            {flows.map((flow, i) => (
              <Box key={flow.id} sx={{ mb: 3, p: 3, background: 'rgba(255,255,255,0.02)', borderRadius: 2 }}>
                <Typography variant="h6" sx={{ color: '#fff', mb: 1 }}>{flow.flow_name}</Typography>
                <Typography sx={{ color: 'rgba(255,255,255,0.5)', mb: 2 }}>{flow.description}</Typography>
                <Box
                  sx={{
                    p: 2,
                    background: '#fff',
                    borderRadius: 2,
                    minHeight: 200,
                  }}
                  dangerouslySetInnerHTML={{ __html: flow.svg_content || '' }}
                />
              </Box>
            ))}

            <Box sx={{ display: 'flex', gap: 2, justifyContent: 'flex-end', mt: 4 }}>
              <Button
                startIcon={<Refresh />}
                onClick={handleGenerateFlows}
                disabled={generating}
                sx={{ color: '#a855f7', textTransform: 'none' }}
              >
                Regenerate
              </Button>
              <Button
                variant="contained"
                endIcon={<ArrowForward />}
                onClick={() => setActiveStep(5)}
                sx={{ background: 'linear-gradient(135deg, #a855f7 0%, #6366f1 100%)', textTransform: 'none' }}
              >
                Generate Prototype
              </Button>
            </Box>
          </Box>
        )}
      </CardContent>
    </Card>
  );

  const renderPrototype = () => (
    <Card sx={{ background: 'rgba(255,255,255,0.03)', border: '1px solid rgba(255,255,255,0.08)', borderRadius: 3 }}>
      <CardContent sx={{ p: 4 }}>
        <Typography variant="h5" sx={{ color: '#fff', mb: 3, fontWeight: 600 }}>
          Interactive Prototype
        </Typography>

        {!prototype ? (
          <Box sx={{ textAlign: 'center', py: 6 }}>
            <TouchApp sx={{ fontSize: 64, color: 'rgba(255,255,255,0.2)', mb: 2 }} />
            <Typography sx={{ color: 'rgba(255,255,255,0.5)', mb: 3 }}>
              Generate a clickable interactive prototype from your wireframes
            </Typography>
            <Button
              variant="contained"
              startIcon={generating ? <CircularProgress size={20} /> : <AutoAwesome />}
              onClick={handleGeneratePrototype}
              disabled={generating}
              sx={{ background: 'linear-gradient(135deg, #a855f7 0%, #6366f1 100%)', textTransform: 'none', px: 4 }}
            >
              Generate Prototype
            </Button>
          </Box>
        ) : (
          <Box>
            <Box
              sx={{
                display: 'flex',
                justifyContent: 'center',
                p: 4,
                background: '#1f2937',
                borderRadius: 3,
                mb: 3,
              }}
            >
              <Box
                sx={{
                  width: 399,
                  height: 836,
                  background: '#000',
                  borderRadius: '40px',
                  padding: '12px',
                  boxShadow: '0 25px 50px -12px rgba(0,0,0,0.5)',
                }}
              >
                <iframe
                  srcDoc={prototype.html_content || ''}
                  title="Prototype Preview"
                  style={{
                    width: '375px',
                    height: '812px',
                    border: 'none',
                    borderRadius: '30px',
                    background: '#fff',
                  }}
                />
              </Box>
            </Box>

            <Box sx={{ display: 'flex', gap: 2, justifyContent: 'center' }}>
              <Button
                variant="outlined"
                startIcon={<Refresh />}
                onClick={handleGeneratePrototype}
                disabled={generating}
                sx={{ borderColor: '#a855f7', color: '#a855f7', textTransform: 'none' }}
              >
                Regenerate
              </Button>
              <Button
                variant="contained"
                startIcon={<Download />}
                onClick={() => {
                  const blob = new Blob([prototype.html_content || ''], { type: 'text/html' });
                  const url = URL.createObjectURL(blob);
                  const a = document.createElement('a');
                  a.href = url;
                  a.download = `${project?.project_name}_prototype.html`;
                  a.click();
                  URL.revokeObjectURL(url);
                }}
                sx={{ background: 'linear-gradient(135deg, #a855f7 0%, #6366f1 100%)', textTransform: 'none' }}
              >
                Download Prototype
              </Button>
            </Box>

            <Box sx={{ textAlign: 'center', mt: 4, p: 3, background: 'rgba(16,185,129,0.1)', borderRadius: 2 }}>
              <CheckCircle sx={{ fontSize: 48, color: '#10b981', mb: 1 }} />
              <Typography variant="h6" sx={{ color: '#10b981' }}>
                Project Complete!
              </Typography>
              <Typography sx={{ color: 'rgba(255,255,255,0.6)' }}>
                Your product discovery journey is complete. You now have SRS, wireframes, user flows, and a clickable prototype.
              </Typography>
            </Box>
          </Box>
        )}
      </CardContent>
    </Card>
  );

  if (loading) {
    return (
      <Box sx={{ minHeight: '100vh', display: 'flex', alignItems: 'center', justifyContent: 'center', background: 'linear-gradient(135deg, #0f0f23 0%, #1a1a2e 50%, #16213e 100%)' }}>
        <CircularProgress sx={{ color: '#a855f7' }} />
      </Box>
    );
  }

  return (
    <Box sx={{ minHeight: '100vh', background: 'linear-gradient(135deg, #0f0f23 0%, #1a1a2e 50%, #16213e 100%)' }}>
      {/* Header */}
      <Box sx={{ py: 2, px: 3, display: 'flex', alignItems: 'center', gap: 2, borderBottom: '1px solid rgba(255,255,255,0.1)' }}>
        <IconButton onClick={() => navigate('/dashboard')} sx={{ color: '#fff' }}>
          <ArrowBack />
        </IconButton>
        <Typography variant="h6" sx={{ color: '#fff', fontWeight: 600 }}>
          {project?.project_name}
        </Typography>
        <Chip
          label={project?.status.replace('_', ' ').toUpperCase()}
          size="small"
          sx={{ background: 'rgba(168,85,247,0.2)', color: '#a855f7' }}
        />
      </Box>

      {generating && (
        <LinearProgress sx={{ '& .MuiLinearProgress-bar': { background: 'linear-gradient(90deg, #a855f7, #6366f1)' } }} />
      )}

      <Container maxWidth="lg" sx={{ py: 4 }}>
        {error && (
          <Alert severity="error" sx={{ mb: 3 }} onClose={() => setError(null)}>
            {error}
          </Alert>
        )}
        {success && (
          <Alert severity="success" sx={{ mb: 3 }} onClose={() => setSuccess(null)}>
            {success}
          </Alert>
        )}

        {/* Stepper */}
        <Stepper
          activeStep={activeStep}
          alternativeLabel
          sx={{
            mb: 4,
            '& .MuiStepLabel-label': { color: 'rgba(255,255,255,0.5)' },
            '& .MuiStepLabel-label.Mui-active': { color: '#fff' },
            '& .MuiStepLabel-label.Mui-completed': { color: '#10b981' },
            '& .MuiStepIcon-root': { color: 'rgba(255,255,255,0.2)' },
            '& .MuiStepIcon-root.Mui-active': { color: '#a855f7' },
            '& .MuiStepIcon-root.Mui-completed': { color: '#10b981' },
          }}
        >
          {steps.map((step, index) => (
            <Step key={step.label}>
              <StepButton onClick={() => setActiveStep(index)}>
                <StepLabel>{step.label}</StepLabel>
              </StepButton>
            </Step>
          ))}
        </Stepper>

        {/* Step Content */}
        <AnimatePresence mode="wait">
          <motion.div
            key={activeStep}
            initial={{ opacity: 0, x: 20 }}
            animate={{ opacity: 1, x: 0 }}
            exit={{ opacity: 0, x: -20 }}
            transition={{ duration: 0.3 }}
          >
            {renderStepContent()}
          </motion.div>
        </AnimatePresence>
      </Container>

      {/* Wireframe Preview Dialog */}
      <Dialog
        open={previewDialogOpen}
        onClose={() => setPreviewDialogOpen(false)}
        maxWidth="md"
        fullWidth
        PaperProps={{
          sx: { background: '#1a1a2e', border: '1px solid rgba(255,255,255,0.1)' },
        }}
      >
        <DialogTitle sx={{ color: '#fff' }}>
          {selectedWireframe?.screen_name}
        </DialogTitle>
        <DialogContent>
          <Box
            sx={{ background: '#fff', borderRadius: 2, p: 2, minHeight: 400 }}
            dangerouslySetInnerHTML={{ __html: selectedWireframe?.svg_content || '' }}
          />
        </DialogContent>
        <DialogActions>
          <Button onClick={() => setPreviewDialogOpen(false)} sx={{ color: '#fff' }}>
            Close
          </Button>
        </DialogActions>
      </Dialog>
    </Box>
  );
};

export default ProjectWizard;


