import React from 'react';
import { useNavigate } from 'react-router-dom';
import {
  Box,
  Button,
  Container,
  Typography,
  Grid,
  Card,
  CardContent,
} from '@mui/material';
import {
  AutoAwesome,
  Description,
  Dashboard as DashboardIcon,
  TouchApp,
  Speed,
  Security,
  ArrowForward,
} from '@mui/icons-material';
import { motion } from 'framer-motion';

const features = [
  {
    icon: <AutoAwesome sx={{ fontSize: 40 }} />,
    title: 'AI-Powered Discovery',
    description: 'Intelligent questions that understand your product vision and gather comprehensive requirements.',
  },
  {
    icon: <Description sx={{ fontSize: 40 }} />,
    title: 'Auto-Generated SRS',
    description: 'Transform answers into professional Software Requirements Specification documents instantly.',
  },
  {
    icon: <DashboardIcon sx={{ fontSize: 40 }} />,
    title: 'Smart Wireframes',
    description: 'AI creates beautiful wireframes based on your requirements and industry best practices.',
  },
  {
    icon: <TouchApp sx={{ fontSize: 40 }} />,
    title: 'Clickable Prototypes',
    description: 'Interactive prototypes with navigation, animations, and real user experience.',
  },
  {
    icon: <Speed sx={{ fontSize: 40 }} />,
    title: 'Lightning Fast',
    description: 'Go from idea to prototype in minutes, not weeks. Save hundreds of hours.',
  },
  {
    icon: <Security sx={{ fontSize: 40 }} />,
    title: 'Enterprise Ready',
    description: 'Secure, scalable, and ready for teams of any size with role-based access.',
  },
];

const Landing: React.FC = () => {
  const navigate = useNavigate();

  return (
    <Box
      sx={{
        minHeight: '100vh',
        background: 'linear-gradient(135deg, #0f0f23 0%, #1a1a2e 50%, #16213e 100%)',
        overflow: 'hidden',
      }}
    >
      {/* Animated background elements */}
      <Box
        sx={{
          position: 'fixed',
          top: 0,
          left: 0,
          right: 0,
          bottom: 0,
          overflow: 'hidden',
          pointerEvents: 'none',
          zIndex: 0,
        }}
      >
        <Box
          sx={{
            position: 'absolute',
            width: 600,
            height: 600,
            borderRadius: '50%',
            background: 'radial-gradient(circle, rgba(168, 85, 247, 0.15) 0%, transparent 70%)',
            top: '-20%',
            right: '-10%',
            animation: 'pulse 8s ease-in-out infinite',
            '@keyframes pulse': {
              '0%, 100%': { transform: 'scale(1)', opacity: 0.5 },
              '50%': { transform: 'scale(1.1)', opacity: 0.8 },
            },
          }}
        />
        <Box
          sx={{
            position: 'absolute',
            width: 500,
            height: 500,
            borderRadius: '50%',
            background: 'radial-gradient(circle, rgba(99, 102, 241, 0.12) 0%, transparent 70%)',
            bottom: '-15%',
            left: '-10%',
            animation: 'pulse 10s ease-in-out infinite 2s',
          }}
        />
      </Box>

      {/* Header */}
      <Box
        component="header"
        sx={{
          position: 'relative',
          zIndex: 10,
          py: 2,
          px: 3,
          display: 'flex',
          justifyContent: 'space-between',
          alignItems: 'center',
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
        <Box sx={{ display: 'flex', gap: 2 }}>
          <Button
            onClick={() => navigate('/login')}
            sx={{
              color: 'rgba(255,255,255,0.8)',
              textTransform: 'none',
              fontWeight: 500,
            }}
          >
            Sign In
          </Button>
          <Button
            variant="contained"
            onClick={() => navigate('/register')}
            sx={{
              background: 'linear-gradient(135deg, #a855f7 0%, #6366f1 100%)',
              textTransform: 'none',
              fontWeight: 600,
              px: 3,
              borderRadius: 2,
            }}
          >
            Get Started
          </Button>
        </Box>
      </Box>

      {/* Hero Section */}
      <Container maxWidth="lg" sx={{ position: 'relative', zIndex: 10 }}>
        <Box
          sx={{
            textAlign: 'center',
            pt: { xs: 8, md: 12 },
            pb: { xs: 8, md: 10 },
          }}
        >
          <motion.div
            initial={{ opacity: 0, y: 30 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.8 }}
          >
            <Typography
              variant="h1"
              sx={{
                fontFamily: '"Space Grotesk", sans-serif',
                fontWeight: 700,
                fontSize: { xs: '2.5rem', sm: '3.5rem', md: '4.5rem' },
                lineHeight: 1.1,
                mb: 3,
                color: '#fff',
              }}
            >
              From Idea to{' '}
              <Box
                component="span"
                sx={{
                  background: 'linear-gradient(135deg, #a855f7 0%, #ec4899 50%, #f97316 100%)',
                  backgroundClip: 'text',
                  WebkitBackgroundClip: 'text',
                  WebkitTextFillColor: 'transparent',
                }}
              >
                Prototype
              </Box>
              <br />
              in Minutes
            </Typography>
          </motion.div>

          <motion.div
            initial={{ opacity: 0, y: 30 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.8, delay: 0.2 }}
          >
            <Typography
              variant="h6"
              sx={{
                color: 'rgba(255,255,255,0.6)',
                maxWidth: 700,
                mx: 'auto',
                mb: 5,
                fontWeight: 400,
                lineHeight: 1.6,
              }}
            >
              AI-powered product discovery that transforms your vision into comprehensive
              requirements, stunning wireframes, and interactive prototypes—automatically.
            </Typography>
          </motion.div>

          <motion.div
            initial={{ opacity: 0, y: 30 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.8, delay: 0.4 }}
          >
            <Box sx={{ display: 'flex', gap: 2, justifyContent: 'center', flexWrap: 'wrap' }}>
              <Button
                variant="contained"
                size="large"
                onClick={() => navigate('/register')}
                endIcon={<ArrowForward />}
                sx={{
                  background: 'linear-gradient(135deg, #a855f7 0%, #6366f1 100%)',
                  textTransform: 'none',
                  fontWeight: 600,
                  fontSize: '1.1rem',
                  px: 4,
                  py: 1.5,
                  borderRadius: 3,
                  boxShadow: '0 8px 32px rgba(168, 85, 247, 0.3)',
                  '&:hover': {
                    boxShadow: '0 12px 40px rgba(168, 85, 247, 0.4)',
                  },
                }}
              >
                Start Building Free
              </Button>
              <Button
                variant="outlined"
                size="large"
                sx={{
                  borderColor: 'rgba(255,255,255,0.3)',
                  color: 'rgba(255,255,255,0.9)',
                  textTransform: 'none',
                  fontWeight: 600,
                  fontSize: '1.1rem',
                  px: 4,
                  py: 1.5,
                  borderRadius: 3,
                  '&:hover': {
                    borderColor: '#a855f7',
                    background: 'rgba(168, 85, 247, 0.1)',
                  },
                }}
              >
                Watch Demo
              </Button>
            </Box>
          </motion.div>
        </Box>

        {/* Preview Image Placeholder */}
        <motion.div
          initial={{ opacity: 0, y: 50 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 1, delay: 0.6 }}
        >
          <Box
            sx={{
              maxWidth: 1000,
              mx: 'auto',
              mb: 12,
              borderRadius: 4,
              overflow: 'hidden',
              background: 'linear-gradient(135deg, rgba(168, 85, 247, 0.2) 0%, rgba(99, 102, 241, 0.2) 100%)',
              border: '1px solid rgba(255,255,255,0.1)',
              p: 1,
            }}
          >
            <Box
              sx={{
                background: 'linear-gradient(135deg, #1a1a2e 0%, #0f0f23 100%)',
                borderRadius: 3,
                p: 4,
                minHeight: 400,
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center',
              }}
            >
              <Box sx={{ textAlign: 'center' }}>
                <AutoAwesome sx={{ fontSize: 80, color: '#a855f7', mb: 2 }} />
                <Typography sx={{ color: 'rgba(255,255,255,0.5)', fontSize: '1.1rem' }}>
                  Interactive Dashboard Preview
                </Typography>
              </Box>
            </Box>
          </Box>
        </motion.div>

        {/* Features Section */}
        <Box sx={{ pb: 12 }}>
          <motion.div
            initial={{ opacity: 0 }}
            whileInView={{ opacity: 1 }}
            viewport={{ once: true }}
            transition={{ duration: 0.8 }}
          >
            <Typography
              variant="h3"
              sx={{
                fontFamily: '"Space Grotesk", sans-serif',
                fontWeight: 700,
                textAlign: 'center',
                mb: 2,
                color: '#fff',
              }}
            >
              Everything You Need
            </Typography>
            <Typography
              sx={{
                textAlign: 'center',
                color: 'rgba(255,255,255,0.6)',
                mb: 6,
                maxWidth: 600,
                mx: 'auto',
              }}
            >
              Powerful AI tools that automate the entire product discovery process
            </Typography>
          </motion.div>

          <Grid container spacing={3}>
            {features.map((feature, index) => (
              <Grid item xs={12} sm={6} md={4} key={index}>
                <motion.div
                  initial={{ opacity: 0, y: 30 }}
                  whileInView={{ opacity: 1, y: 0 }}
                  viewport={{ once: true }}
                  transition={{ duration: 0.5, delay: index * 0.1 }}
                >
                  <Card
                    sx={{
                      height: '100%',
                      background: 'rgba(255, 255, 255, 0.03)',
                      backdropFilter: 'blur(10px)',
                      border: '1px solid rgba(255, 255, 255, 0.08)',
                      borderRadius: 3,
                      transition: 'all 0.3s ease',
                      '&:hover': {
                        transform: 'translateY(-8px)',
                        borderColor: 'rgba(168, 85, 247, 0.3)',
                        boxShadow: '0 20px 40px rgba(0,0,0,0.3)',
                      },
                    }}
                  >
                    <CardContent sx={{ p: 4 }}>
                      <Box
                        sx={{
                          color: '#a855f7',
                          mb: 2,
                        }}
                      >
                        {feature.icon}
                      </Box>
                      <Typography
                        variant="h6"
                        sx={{
                          fontFamily: '"Space Grotesk", sans-serif',
                          fontWeight: 600,
                          mb: 1.5,
                          color: '#fff',
                        }}
                      >
                        {feature.title}
                      </Typography>
                      <Typography
                        sx={{
                          color: 'rgba(255,255,255,0.6)',
                          lineHeight: 1.6,
                        }}
                      >
                        {feature.description}
                      </Typography>
                    </CardContent>
                  </Card>
                </motion.div>
              </Grid>
            ))}
          </Grid>
        </Box>

        {/* CTA Section */}
        <Box
          sx={{
            textAlign: 'center',
            py: 10,
            borderTop: '1px solid rgba(255,255,255,0.1)',
          }}
        >
          <motion.div
            initial={{ opacity: 0, y: 30 }}
            whileInView={{ opacity: 1, y: 0 }}
            viewport={{ once: true }}
            transition={{ duration: 0.8 }}
          >
            <Typography
              variant="h3"
              sx={{
                fontFamily: '"Space Grotesk", sans-serif',
                fontWeight: 700,
                mb: 2,
                color: '#fff',
              }}
            >
              Ready to Transform Your Ideas?
            </Typography>
            <Typography
              sx={{
                color: 'rgba(255,255,255,0.6)',
                mb: 4,
                maxWidth: 500,
                mx: 'auto',
              }}
            >
              Join thousands of product teams who have accelerated their discovery process
            </Typography>
            <Button
              variant="contained"
              size="large"
              onClick={() => navigate('/register')}
              sx={{
                background: 'linear-gradient(135deg, #a855f7 0%, #6366f1 100%)',
                textTransform: 'none',
                fontWeight: 600,
                fontSize: '1.1rem',
                px: 5,
                py: 1.5,
                borderRadius: 3,
                boxShadow: '0 8px 32px rgba(168, 85, 247, 0.3)',
              }}
            >
              Get Started for Free
            </Button>
          </motion.div>
        </Box>

        {/* Footer */}
        <Box
          component="footer"
          sx={{
            py: 4,
            borderTop: '1px solid rgba(255,255,255,0.1)',
            textAlign: 'center',
          }}
        >
          <Typography sx={{ color: 'rgba(255,255,255,0.4)' }}>
            © 2024 ProductForge. Built with AI for builders.
          </Typography>
        </Box>
      </Container>
    </Box>
  );
};

export default Landing;

