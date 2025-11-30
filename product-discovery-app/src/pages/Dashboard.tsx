import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import {
  Box,
  Container,
  Typography,
  Grid,
  Card,
  CardContent,
  CardActions,
  Button,
  Chip,
  IconButton,
  Menu,
  MenuItem,
  Dialog,
  DialogTitle,
  DialogContent,
  DialogActions,
  TextField,
  FormControl,
  InputLabel,
  Select,
  CircularProgress,
  Alert,
} from '@mui/material';
import {
  Add,
  MoreVert,
  Folder,
  Edit,
  Delete,
  ContentCopy,
  Logout,
  Description,
  Dashboard as DashboardIcon,
  TouchApp,
} from '@mui/icons-material';
import { motion } from 'framer-motion';
import { useAuth } from '../contexts/AuthContext';
import { projectService } from '../services/project.service';
import { Project, ProjectCreate, ProductType, ProjectStatus } from '../types';

const statusColors: Record<ProjectStatus, string> = {
  draft: '#6b7280',
  requirements: '#f59e0b',
  srs_generated: '#3b82f6',
  design_in_progress: '#8b5cf6',
  completed: '#10b981',
};

const statusLabels: Record<ProjectStatus, string> = {
  draft: 'Draft',
  requirements: 'Requirements',
  srs_generated: 'SRS Ready',
  design_in_progress: 'Designing',
  completed: 'Completed',
};

const productTypeLabels: Record<ProductType, string> = {
  web_app: 'Web App',
  mobile_app: 'Mobile App',
  desktop_app: 'Desktop App',
  api: 'API',
  other: 'Other',
};

const Dashboard: React.FC = () => {
  const navigate = useNavigate();
  const { user, logout } = useAuth();
  const [projects, setProjects] = useState<Project[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [createDialogOpen, setCreateDialogOpen] = useState(false);
  const [menuAnchor, setMenuAnchor] = useState<null | HTMLElement>(null);
  const [selectedProject, setSelectedProject] = useState<Project | null>(null);
  const [newProject, setNewProject] = useState<ProjectCreate>({
    project_name: '',
    description: '',
    product_type: 'web_app',
    target_users: '',
  });

  useEffect(() => {
    loadProjects();
  }, []);

  const loadProjects = async () => {
    try {
      setLoading(true);
      const data = await projectService.getProjects();
      setProjects(data.projects);
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Failed to load projects');
    } finally {
      setLoading(false);
    }
  };

  const handleCreateProject = async () => {
    try {
      const project = await projectService.createProject(newProject);
      setProjects([project, ...projects]);
      setCreateDialogOpen(false);
      setNewProject({
        project_name: '',
        description: '',
        product_type: 'web_app',
        target_users: '',
      });
      navigate(`/project/${project.id}`);
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Failed to create project');
    }
  };

  const handleDeleteProject = async () => {
    if (!selectedProject) return;
    try {
      await projectService.deleteProject(selectedProject.id);
      setProjects(projects.filter(p => p.id !== selectedProject.id));
      setMenuAnchor(null);
      setSelectedProject(null);
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Failed to delete project');
    }
  };

  const handleDuplicateProject = async () => {
    if (!selectedProject) return;
    try {
      const newProj = await projectService.duplicateProject(selectedProject.id);
      setProjects([newProj, ...projects]);
      setMenuAnchor(null);
      setSelectedProject(null);
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Failed to duplicate project');
    }
  };

  const getProjectProgress = (status: ProjectStatus): number => {
    const progressMap: Record<ProjectStatus, number> = {
      draft: 10,
      requirements: 30,
      srs_generated: 50,
      design_in_progress: 75,
      completed: 100,
    };
    return progressMap[status];
  };

  return (
    <Box
      sx={{
        minHeight: '100vh',
        background: 'linear-gradient(135deg, #0f0f23 0%, #1a1a2e 50%, #16213e 100%)',
      }}
    >
      {/* Header */}
      <Box
        sx={{
          py: 2,
          px: 3,
          display: 'flex',
          justifyContent: 'space-between',
          alignItems: 'center',
          borderBottom: '1px solid rgba(255,255,255,0.1)',
        }}
      >
        <Typography
          variant="h5"
          sx={{
            fontFamily: '"Space Grotesk", sans-serif',
            fontWeight: 700,
            background: 'linear-gradient(135deg, #a855f7 0%, #6366f1 100%)',
            backgroundClip: 'text',
            WebkitBackgroundClip: 'text',
            WebkitTextFillColor: 'transparent',
          }}
        >
          ProductForge
        </Typography>
        <Box sx={{ display: 'flex', alignItems: 'center', gap: 2 }}>
          <Typography sx={{ color: 'rgba(255,255,255,0.6)' }}>
            Welcome, {user?.name}
          </Typography>
          <IconButton onClick={logout} sx={{ color: 'rgba(255,255,255,0.6)' }}>
            <Logout />
          </IconButton>
        </Box>
      </Box>

      <Container maxWidth="lg" sx={{ py: 4 }}>
        {error && (
          <Alert severity="error" sx={{ mb: 3 }} onClose={() => setError(null)}>
            {error}
          </Alert>
        )}

        {/* Stats Overview */}
        <Grid container spacing={3} sx={{ mb: 4 }}>
          {[
            { label: 'Total Projects', value: projects.length, icon: <Folder /> },
            { label: 'In Progress', value: projects.filter(p => p.status !== 'completed').length, icon: <DashboardIcon /> },
            { label: 'Completed', value: projects.filter(p => p.status === 'completed').length, icon: <TouchApp /> },
          ].map((stat, index) => (
            <Grid item xs={12} sm={4} key={index}>
              <motion.div
                initial={{ opacity: 0, y: 20 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ duration: 0.5, delay: index * 0.1 }}
              >
                <Card
                  sx={{
                    background: 'rgba(255, 255, 255, 0.03)',
                    backdropFilter: 'blur(10px)',
                    border: '1px solid rgba(255, 255, 255, 0.08)',
                    borderRadius: 3,
                  }}
                >
                  <CardContent sx={{ display: 'flex', alignItems: 'center', gap: 2 }}>
                    <Box sx={{ color: '#a855f7' }}>{stat.icon}</Box>
                    <Box>
                      <Typography variant="h4" sx={{ color: '#fff', fontWeight: 700 }}>
                        {stat.value}
                      </Typography>
                      <Typography sx={{ color: 'rgba(255,255,255,0.5)' }}>
                        {stat.label}
                      </Typography>
                    </Box>
                  </CardContent>
                </Card>
              </motion.div>
            </Grid>
          ))}
        </Grid>

        {/* Projects Header */}
        <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', mb: 3 }}>
          <Typography variant="h5" sx={{ color: '#fff', fontWeight: 600 }}>
            Your Projects
          </Typography>
          <Button
            variant="contained"
            startIcon={<Add />}
            onClick={() => setCreateDialogOpen(true)}
            sx={{
              background: 'linear-gradient(135deg, #a855f7 0%, #6366f1 100%)',
              textTransform: 'none',
              fontWeight: 600,
              borderRadius: 2,
            }}
          >
            New Project
          </Button>
        </Box>

        {/* Projects Grid */}
        {loading ? (
          <Box sx={{ display: 'flex', justifyContent: 'center', py: 8 }}>
            <CircularProgress sx={{ color: '#a855f7' }} />
          </Box>
        ) : projects.length === 0 ? (
          <Card
            sx={{
              background: 'rgba(255, 255, 255, 0.03)',
              border: '1px solid rgba(255, 255, 255, 0.08)',
              borderRadius: 3,
              p: 6,
              textAlign: 'center',
            }}
          >
            <Description sx={{ fontSize: 64, color: 'rgba(255,255,255,0.2)', mb: 2 }} />
            <Typography variant="h6" sx={{ color: '#fff', mb: 1 }}>
              No projects yet
            </Typography>
            <Typography sx={{ color: 'rgba(255,255,255,0.5)', mb: 3 }}>
              Create your first project to get started with AI-powered discovery
            </Typography>
            <Button
              variant="contained"
              startIcon={<Add />}
              onClick={() => setCreateDialogOpen(true)}
              sx={{
                background: 'linear-gradient(135deg, #a855f7 0%, #6366f1 100%)',
                textTransform: 'none',
                fontWeight: 600,
              }}
            >
              Create Project
            </Button>
          </Card>
        ) : (
          <Grid container spacing={3}>
            {projects.map((project, index) => (
              <Grid item xs={12} sm={6} md={4} key={project.id}>
                <motion.div
                  initial={{ opacity: 0, y: 20 }}
                  animate={{ opacity: 1, y: 0 }}
                  transition={{ duration: 0.5, delay: index * 0.05 }}
                >
                  <Card
                    sx={{
                      height: '100%',
                      background: 'rgba(255, 255, 255, 0.03)',
                      border: '1px solid rgba(255, 255, 255, 0.08)',
                      borderRadius: 3,
                      cursor: 'pointer',
                      transition: 'all 0.3s ease',
                      '&:hover': {
                        transform: 'translateY(-4px)',
                        borderColor: 'rgba(168, 85, 247, 0.3)',
                      },
                    }}
                    onClick={() => navigate(`/project/${project.id}`)}
                  >
                    <CardContent>
                      <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', mb: 2 }}>
                        <Box>
                          <Typography variant="h6" sx={{ color: '#fff', fontWeight: 600, mb: 0.5 }}>
                            {project.project_name}
                          </Typography>
                          <Chip
                            label={productTypeLabels[project.product_type]}
                            size="small"
                            sx={{
                              background: 'rgba(168, 85, 247, 0.2)',
                              color: '#a855f7',
                              fontSize: '0.7rem',
                            }}
                          />
                        </Box>
                        <IconButton
                          size="small"
                          onClick={(e) => {
                            e.stopPropagation();
                            setSelectedProject(project);
                            setMenuAnchor(e.currentTarget);
                          }}
                          sx={{ color: 'rgba(255,255,255,0.5)' }}
                        >
                          <MoreVert />
                        </IconButton>
                      </Box>

                      <Typography
                        sx={{
                          color: 'rgba(255,255,255,0.5)',
                          fontSize: '0.875rem',
                          mb: 2,
                          display: '-webkit-box',
                          WebkitLineClamp: 2,
                          WebkitBoxOrient: 'vertical',
                          overflow: 'hidden',
                          minHeight: 40,
                        }}
                      >
                        {project.description || 'No description'}
                      </Typography>

                      <Box sx={{ mb: 2 }}>
                        <Box sx={{ display: 'flex', justifyContent: 'space-between', mb: 1 }}>
                          <Chip
                            label={statusLabels[project.status]}
                            size="small"
                            sx={{
                              background: `${statusColors[project.status]}20`,
                              color: statusColors[project.status],
                              fontWeight: 500,
                            }}
                          />
                          <Typography sx={{ color: 'rgba(255,255,255,0.4)', fontSize: '0.75rem' }}>
                            {getProjectProgress(project.status)}%
                          </Typography>
                        </Box>
                        <Box
                          sx={{
                            height: 4,
                            borderRadius: 2,
                            background: 'rgba(255,255,255,0.1)',
                            overflow: 'hidden',
                          }}
                        >
                          <Box
                            sx={{
                              height: '100%',
                              width: `${getProjectProgress(project.status)}%`,
                              background: `linear-gradient(90deg, ${statusColors[project.status]}, ${statusColors[project.status]}80)`,
                              transition: 'width 0.3s ease',
                            }}
                          />
                        </Box>
                      </Box>

                      <Typography sx={{ color: 'rgba(255,255,255,0.3)', fontSize: '0.75rem' }}>
                        Updated {new Date(project.updated_at).toLocaleDateString()}
                      </Typography>
                    </CardContent>
                  </Card>
                </motion.div>
              </Grid>
            ))}
          </Grid>
        )}
      </Container>

      {/* Context Menu */}
      <Menu
        anchorEl={menuAnchor}
        open={Boolean(menuAnchor)}
        onClose={() => {
          setMenuAnchor(null);
          setSelectedProject(null);
        }}
        PaperProps={{
          sx: {
            background: '#1a1a2e',
            border: '1px solid rgba(255,255,255,0.1)',
          },
        }}
      >
        <MenuItem
          onClick={() => {
            if (selectedProject) navigate(`/project/${selectedProject.id}`);
            setMenuAnchor(null);
          }}
          sx={{ color: '#fff' }}
        >
          <Edit sx={{ mr: 1, fontSize: 20 }} /> Edit
        </MenuItem>
        <MenuItem onClick={handleDuplicateProject} sx={{ color: '#fff' }}>
          <ContentCopy sx={{ mr: 1, fontSize: 20 }} /> Duplicate
        </MenuItem>
        <MenuItem onClick={handleDeleteProject} sx={{ color: '#ef4444' }}>
          <Delete sx={{ mr: 1, fontSize: 20 }} /> Delete
        </MenuItem>
      </Menu>

      {/* Create Project Dialog */}
      <Dialog
        open={createDialogOpen}
        onClose={() => setCreateDialogOpen(false)}
        maxWidth="sm"
        fullWidth
        PaperProps={{
          sx: {
            background: '#1a1a2e',
            border: '1px solid rgba(255,255,255,0.1)',
            borderRadius: 3,
          },
        }}
      >
        <DialogTitle sx={{ color: '#fff', fontWeight: 600 }}>
          Create New Project
        </DialogTitle>
        <DialogContent>
          <TextField
            fullWidth
            label="Project Name"
            value={newProject.project_name}
            onChange={(e) => setNewProject({ ...newProject, project_name: e.target.value })}
            sx={{ mt: 2, mb: 2 }}
          />
          <TextField
            fullWidth
            label="Description"
            multiline
            rows={3}
            value={newProject.description}
            onChange={(e) => setNewProject({ ...newProject, description: e.target.value })}
            sx={{ mb: 2 }}
          />
          <FormControl fullWidth sx={{ mb: 2 }}>
            <InputLabel>Product Type</InputLabel>
            <Select
              value={newProject.product_type}
              label="Product Type"
              onChange={(e) => setNewProject({ ...newProject, product_type: e.target.value as ProductType })}
            >
              <MenuItem value="web_app">Web Application</MenuItem>
              <MenuItem value="mobile_app">Mobile Application</MenuItem>
              <MenuItem value="desktop_app">Desktop Application</MenuItem>
              <MenuItem value="api">API / Backend</MenuItem>
              <MenuItem value="other">Other</MenuItem>
            </Select>
          </FormControl>
          <TextField
            fullWidth
            label="Target Users"
            placeholder="e.g., Small business owners, Developers, etc."
            value={newProject.target_users}
            onChange={(e) => setNewProject({ ...newProject, target_users: e.target.value })}
          />
        </DialogContent>
        <DialogActions sx={{ p: 3, pt: 0 }}>
          <Button onClick={() => setCreateDialogOpen(false)} sx={{ color: 'rgba(255,255,255,0.6)' }}>
            Cancel
          </Button>
          <Button
            variant="contained"
            onClick={handleCreateProject}
            disabled={!newProject.project_name}
            sx={{
              background: 'linear-gradient(135deg, #a855f7 0%, #6366f1 100%)',
              textTransform: 'none',
            }}
          >
            Create Project
          </Button>
        </DialogActions>
      </Dialog>
    </Box>
  );
};

export default Dashboard;

