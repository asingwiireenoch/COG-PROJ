import React, { useState } from 'react';
import {
  Container,
  Typography,
  Box,
  Paper,
  TextField,
  Button,
  CircularProgress,
  Alert,
  Card,
  CardContent,
  CardActions,
  Chip,
  Stepper,
  Step,
  StepLabel,
  Grid,
  AppBar,
  Toolbar,
  Avatar,
  LinearProgress,
  Fade,
  Zoom,
  IconButton,
  Tooltip,
  Dialog,
  DialogTitle,
  DialogContent,
  DialogActions
} from '@mui/material';
import {
  Send,
  School,
  LocalLibrary,
  TrendingUp,
  MenuBook,
  Lightbulb,
  Explore,
  Star,
  CheckCircle,
  Launch,
  AutoAwesome,
  ThumbUp,
  ThumbDown,
  Insights
} from '@mui/icons-material';
import { AccountCircle, Logout } from '@mui/icons-material';
import axios from 'axios';
import './App.css';
// allow axios requests to include cookies (refresh token is in HttpOnly cookie)
axios.defaults.withCredentials = true;

const API_BASE_URL = process.env.REACT_APP_API_URL || 'http://localhost:5000';

function App() {
  const [query, setQuery] = useState('');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  // Authentication state
  const [authToken, setAuthToken] = useState(localStorage.getItem('elimu_token') || null);
  const [currentUser, setCurrentUser] = useState(localStorage.getItem('elimu_user') || null);
  const [authDialogOpen, setAuthDialogOpen] = useState(false);
  const [authMode, setAuthMode] = useState('login'); // or 'register'
  const [authForm, setAuthForm] = useState({ username: '', password: '' });
  const [authLoading, setAuthLoading] = useState(false);
  const [authError, setAuthError] = useState(null);
  const [backendConnected, setBackendConnected] = useState(true);
  const [profileOpen, setProfileOpen] = useState(false);
  const [profileData, setProfileData] = useState(null);
  // Admin quizzes management
  const [adminOpen, setAdminOpen] = useState(false);
  const [adminQuizzes, setAdminQuizzes] = useState([]);
  const [adminLoading, setAdminLoading] = useState(false);
  const [adminForm, setAdminForm] = useState({ id: '', title: '', description: '', questions: [] });
  const [adminError, setAdminError] = useState(null);
  const [understanding, setUnderstanding] = useState(null);
  const [recommendations, setRecommendations] = useState(null);
  const [learningPath, setLearningPath] = useState(null);
  const [feedbackSubmitted, setFeedbackSubmitted] = useState({});
  const [learningInsights, setLearningInsights] = useState(null);
  const [directAnswers, setDirectAnswers] = useState(null);
  // Quiz runner state
  const [quizOpen, setQuizOpen] = useState(false);
  const [quizData, setQuizData] = useState(null);
  const [quizIndex, setQuizIndex] = useState(0);
  const [quizAnswers, setQuizAnswers] = useState({});
  const [quizScore, setQuizScore] = useState(null);

  const handleQuery = async () => {
    if (!query.trim()) {
      setError('Please enter a learning query');
      return;
    }

    setLoading(true);
    setError(null);
    setUnderstanding(null);
    setRecommendations(null);
    setLearningPath(null);
    setDirectAnswers(null);

    try {
      // Step 1: Process query through understanding engine
      const understandingResponse = await axios.post(`${API_BASE_URL}/api/query`, {
        query: query
      });

      setUnderstanding(understandingResponse.data);

      // Step 2: Get direct answers with key words
      try {
        const answerResponse = await axios.post(`${API_BASE_URL}/api/answer`, {
          query: query
        });
        setDirectAnswers(answerResponse.data);
      } catch (answerErr) {
        console.warn('Could not fetch direct answers:', answerErr);
      }

      // Step 3: Get recommendations
      const recommendResponse = await axios.post(`${API_BASE_URL}/api/recommend`, {
        query: query,
        embedding: understandingResponse.data.embedding,
        concepts: understandingResponse.data.concepts,
        requires_local_context: understandingResponse.data.requires_local_context,
        learning_level: understandingResponse.data.learning_level
      });

      setRecommendations(recommendResponse.data.recommendations);
      setLearningPath(recommendResponse.data.learning_path);
    } catch (err) {
      setError(err.response?.data?.error || err.message || 'An error occurred');
      console.error('Error:', err);
    } finally {
      setLoading(false);
    }
  };

  // Small helper to create an inline SVG thumbnail as a data URI
  const svgThumbnail = (rec) => {
    const type = (rec?.type || '').toLowerCase();
    // choose accent color by type (green-focused palette)
    let color1 = '#bbf7d0'; // light green
    let color2 = '#10b981'; // primary green
    let symbol = 'R';
    if (type.includes('quiz')) { symbol = 'Q'; }
    else if (type.includes('article') || type.includes('paper')) { symbol = 'A'; }
    else if (type.includes('video')) { symbol = 'V'; }

    const title = (rec?.title || '').replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');

    const svg = `
      <svg xmlns='http://www.w3.org/2000/svg' width='800' height='400'>
        <defs>
          <linearGradient id='g' x1='0' x2='1' y1='0' y2='1'>
            <stop offset='0' stop-color='${color1}' stop-opacity='0.95'/>
            <stop offset='1' stop-color='${color2}' stop-opacity='0.95'/>
          </linearGradient>
        </defs>
        <rect width='100%' height='100%' rx='14' fill='url(#g)' />
        <circle cx='48' cy='48' r='36' fill='rgba(255,255,255,0.95)' />
        <text x='40' y='62' font-family='Inter, Arial, sans-serif' font-size='42' fill='${color2}' font-weight='700'>${symbol}</text>
        <text x='120' y='64' font-family='Inter, Arial, sans-serif' font-size='28' fill='rgba(255,255,255,0.95)'>${title.substring(0, 60)}</text>
      </svg>`;

    return `data:image/svg+xml;utf8,${encodeURIComponent(svg)}`;
  };

  const handleKeyPress = (e) => {
    if (e.key === 'Enter' && !e.shiftKey && !loading) {
      e.preventDefault();
      handleQuery();
    }
  };

  // Check backend health on mount and periodically
  React.useEffect(() => {
    const checkHealth = async () => {
      try {
        const response = await axios.get(`${API_BASE_URL}/api/health`, { timeout: 5000 });
        if (response.status === 200) {
          setBackendConnected(true);
        }
      } catch (err) {
        setBackendConnected(false);
        console.warn('Backend health check failed:', err.message);
      }
    };

    checkHealth();
    const interval = setInterval(checkHealth, 30000); // Check every 30 seconds
    return () => clearInterval(interval);
  }, []);

  // Keep axios Authorization header in sync with token
  React.useEffect(() => {
    if (authToken) {
      axios.defaults.headers.common['Authorization'] = `Bearer ${authToken}`;
    } else {
      delete axios.defaults.headers.common['Authorization'];
    }
  }, [authToken]);

  // Intercept errors and handle network/auth issues
  React.useEffect(() => {
    let isRefreshing = false;
    let refreshPromise = null;

    const resInterceptor = axios.interceptors.response.use(
      (r) => r,
      async (err) => {
        const status = err?.response?.status;
        const originalConfig = err.config;
        const isNetworkError = !err.response && err.code === 'ERR_NETWORK';

        // Handle network errors
        if (isNetworkError) {
          setBackendConnected(false);
          const errorMessage = `Cannot connect to server. Please ensure the backend is running on ${API_BASE_URL}`;
          if (originalConfig.url?.includes('/api/auth')) {
            setAuthError(errorMessage);
          } else {
            setError(errorMessage);
          }
          return Promise.reject(err);
        }

        // Handle 401 - token expired or invalid
        if (status === 401) {
          // Skip refresh if this is already a refresh request
          if (originalConfig.url?.includes('/api/auth/refresh')) {
            setAuthToken(null);
            setCurrentUser(null);
            localStorage.removeItem('elimu_token');
            localStorage.removeItem('elimu_user');
            setAuthError('Session expired — please sign in again');
            setAuthMode('login');
            setAuthDialogOpen(true);
            return Promise.reject(err);
          }

          // Attempt to refresh token
          if (!isRefreshing) {
            isRefreshing = true;
            refreshPromise = axios.post(`${API_BASE_URL}/api/auth/refresh`, {}, { timeout: 5000 })
              .then(r => r.data.token)
              .catch(e => {
                console.warn('Token refresh failed:', e);
                return null;
              })
              .finally(() => { isRefreshing = false; });
          }

          const newToken = await refreshPromise;
          if (newToken) {
            // Success — update auth and retry request
            setAuthToken(newToken);
            localStorage.setItem('elimu_token', newToken);
            axios.defaults.headers.common['Authorization'] = `Bearer ${newToken}`;

            // Retry original request
            originalConfig.headers = originalConfig.headers || {};
            originalConfig.headers['Authorization'] = `Bearer ${newToken}`;
            return axios(originalConfig);
          }

          // Refresh failed — clear and prompt login
          setAuthToken(null);
          setCurrentUser(null);
          localStorage.removeItem('elimu_token');
          localStorage.removeItem('elimu_user');
          setAuthError('Session expired — please sign in again');
          setAuthMode('login');
          setAuthDialogOpen(true);
        }

        return Promise.reject(err);
      }
    );

    return () => axios.interceptors.response.eject(resInterceptor);
  }, []);

  // Show auth dialog when not authenticated; close it when authToken appears
  React.useEffect(() => {
    if (!authToken) setAuthDialogOpen(true);
    else setAuthDialogOpen(false);
  }, [authToken]);

  const openAuth = (mode = 'login') => {
    setAuthMode(mode);
    setAuthDialogOpen(true);
    setAuthError(null);
  };

  const closeAuth = () => {
    setAuthDialogOpen(false);
    setAuthForm({ username: '', password: '' });
    setAuthError(null);
  };

  // Password validation
  const validatePassword = (password) => {
    if (password.length < 6) {
      return 'Password must be at least 6 characters long';
    }
    if (password.length > 128) {
      return 'Password must be less than 128 characters';
    }
    return null;
  };

  // Username validation
  const validateUsername = (username) => {
    if (username.length < 3) {
      return 'Username must be at least 3 characters long';
    }
    if (username.length > 50) {
      return 'Username must be less than 50 characters';
    }
    if (!/^[a-zA-Z0-9_-]+$/.test(username)) {
      return 'Username can only contain letters, numbers, underscores, and hyphens';
    }
    return null;
  };

  const handleAuthSubmit = async () => {
    setAuthLoading(true);
    setAuthError(null);

    // Validate inputs
    const usernameError = validateUsername(authForm.username);
    if (usernameError) {
      setAuthError(usernameError);
      setAuthLoading(false);
      return;
    }

    const passwordError = validatePassword(authForm.password);
    if (passwordError) {
      setAuthError(passwordError);
      setAuthLoading(false);
      return;
    }

    // Check backend connection
    if (!backendConnected) {
      setAuthError(`Cannot connect to server. Please ensure the backend is running on ${API_BASE_URL}`);
      setAuthLoading(false);
      return;
    }

    try {
      if (authMode === 'register') {
        const registerRes = await axios.post(
          `${API_BASE_URL}/api/auth/register`,
          {
            username: authForm.username.trim(),
            password: authForm.password
          },
          { timeout: 10000 }
        );

        if (registerRes.status !== 201) {
          throw new Error('Registration failed');
        }
        // After register, proceed to login automatically
      }

      const res = await axios.post(
        `${API_BASE_URL}/api/auth/login`,
        {
          username: authForm.username.trim(),
          password: authForm.password
        },
        { timeout: 10000 }
      );

      if (res.data.token && res.data.username) {
        const token = res.data.token;
        const user = res.data.username;

        setAuthToken(token);
        setCurrentUser(user);
        localStorage.setItem('elimu_token', token);
        localStorage.setItem('elimu_user', user);
        setBackendConnected(true);

        closeAuth();
      } else {
        throw new Error('Invalid response from server');
      }
    } catch (err) {
      if (err.code === 'ERR_NETWORK' || !err.response) {
        setBackendConnected(false);
        setAuthError(`Network error: Cannot connect to server at ${API_BASE_URL}. Please ensure the backend is running.`);
      } else if (err.response?.status === 401) {
        setAuthError('Invalid username or password. Please try again.');
      } else if (err.response?.status === 400) {
        setAuthError(err.response?.data?.error || 'Invalid input. Please check your credentials.');
      } else if (err.response?.status === 409) {
        setAuthError('Username already exists. Please choose a different username.');
      } else {
        setAuthError(err.response?.data?.error || err.message || 'Authentication failed. Please try again.');
      }
      console.error('Auth error:', err);
    } finally {
      setAuthLoading(false);
    }
  };

  const handleLogout = () => {
    try { axios.post(`${API_BASE_URL}/api/auth/logout`); } catch (e) { /* ignore */ }
    setAuthToken(null);
    setCurrentUser(null);
    localStorage.removeItem('elimu_token');
    localStorage.removeItem('elimu_user');
  };

  const openProfile = async () => {
    try {
      setProfileOpen(true);
      const res = await axios.get(`${API_BASE_URL}/api/me`);
      setProfileData(res.data.profile || { username: res.data.username });
    } catch (err) {
      console.error('Could not fetch profile', err);
      setProfileData(null);
    }
  };

  const openAdmin = async () => {
    setAdminOpen(true);
    await fetchAdminQuizzes();
  };

  const fetchAdminQuizzes = async () => {
    setAdminLoading(true);
    try {
      const res = await axios.get(`${API_BASE_URL}/api/quizzes`);
      setAdminQuizzes(res.data || []);
    } catch (err) {
      console.error('Could not load quizzes', err);
      setAdminError('Could not load quizzes');
    } finally {
      setAdminLoading(false);
    }
  };

  const createQuizAdmin = async () => {
    try {
      setAdminError(null);
      const payload = { ...adminForm };
      // if id exists, call update instead
      const exists = adminQuizzes.find(q => q.id === payload.id);
      if (exists) {
        await updateQuizAdmin(payload.id, payload);
        await fetchAdminQuizzes();
        setAdminForm({ id: '', title: '', description: '', questions: [] });
        return;
      }

      const res = await axios.post(`${API_BASE_URL}/api/quizzes`, payload);
      if (res.status === 201) {
        await fetchAdminQuizzes();
        setAdminForm({ id: '', title: '', description: '', questions: [] });
      }
    } catch (err) {
      setAdminError(err.response?.data?.error || err.message || 'Could not create quiz');
    }
  };

  const updateQuizAdmin = async (id, data) => {
    try {
      await axios.put(`${API_BASE_URL}/api/quizzes/${encodeURIComponent(id)}`, data);
      await fetchAdminQuizzes();
    } catch (err) {
      setAdminError(err.response?.data?.error || err.message || 'Could not update quiz');
    }
  };

  const deleteQuizAdmin = async (id) => {
    try {
      await axios.delete(`${API_BASE_URL}/api/quizzes/${encodeURIComponent(id)}`);
      await fetchAdminQuizzes();
    } catch (err) {
      setAdminError(err.response?.data?.error || err.message || 'Could not delete quiz');
    }
  };

  const openQuiz = async (rec) => {
    // rec may include id or url; try to fetch from backend first by id
    const id = rec?.id;
    try {
      let qdata = null;
      if (id) {
        const res = await axios.get(`${API_BASE_URL}/api/quizzes/${id}`);
        qdata = res.data;
      }

      if (!qdata && rec?.quiz) {
        qdata = rec.quiz;
      }

      if (!qdata) {
        // fallback: open external url
        if (rec?.url) window.open(rec.url, '_blank', 'noopener');
        return;
      }

      setQuizData(qdata);
      setQuizIndex(0);
      setQuizAnswers({});
      setQuizScore(null);
      setQuizOpen(true);
    } catch (err) {
      console.error('Could not load quiz', err);
      if (rec?.url) window.open(rec.url, '_blank', 'noopener');
    }
  };

  const closeQuiz = () => {
    setQuizOpen(false);
    setQuizData(null);
    setQuizIndex(0);
    setQuizAnswers({});
    setQuizScore(null);
  };

  const selectAnswer = (questionId, choiceIndex) => {
    setQuizAnswers(prev => ({ ...prev, [questionId]: choiceIndex }));
  };

  const submitQuiz = () => {
    if (!quizData) return;
    let correct = 0;
    for (const q of quizData.questions || []) {
      if (quizAnswers[q.id] === q.answer_index) correct += 1;
    }
    setQuizScore({ correct, total: (quizData.questions || []).length });
  };

  // Gate: disallow main interactions unless user is authenticated
  const isAuthenticated = !!authToken;

  const exampleQueries = [
    "Explain the basics of quantum computing and show me how it could be relevant for solving problems in Uganda",
    "Recommend resources for learning machine learning",
    "What is blockchain and how can it be used in supply chain management?",
    "Help me understand artificial intelligence with local applications"
  ];

  const submitFeedback = async (recommendationId, rating, rec) => {
    if (!authToken) {
      // Ask user to authenticate first
      openAuth('login');
      return;
    }
    try {
      await axios.post(`${API_BASE_URL}/api/feedback`, {
        recommendation_id: recommendationId,
        rating: rating,
        completed: false,
        concepts: understanding?.concepts || [],
        intent: understanding?.intent || '',
        learning_level: understanding?.learning_level || 'intermediate'
      });

      setFeedbackSubmitted({ ...feedbackSubmitted, [recommendationId]: rating });
    } catch (err) {
      console.error('Error submitting feedback:', err);
    }
  };

  const fetchLearningInsights = async () => {
    try {
      const response = await axios.get(`${API_BASE_URL}/api/learning/insights`);
      setLearningInsights(response.data);
    } catch (err) {
      console.error('Error fetching insights:', err);
    }
  };

  const enrichDataFromOpenSources = async () => {
    if (!isAuthenticated) {
      openAuth('login');
      return;
    }

    try {
      setLoading(true);
      setError(null);
      const response = await axios.post(`${API_BASE_URL}/api/data/enrich`, {
        topics: []
      });
      alert(`✅ Success! Enriched dataset with ${response.data.new_resources} new resources from open sources.\nTotal resources: ${response.data.total_resources}`);
    } catch (err) {
      setError(err.response?.data?.error || err.message || 'Error enriching data');
      console.error('Error enriching data:', err);
    } finally {
      setLoading(false);
    }
  };

  // Derived recommendation subsets for quizzes and articles
  const quizzes = recommendations
    ? recommendations.filter(r => (r.type || '').toLowerCase().includes('quiz'))
    : [];

  const articles = recommendations
    ? recommendations.filter(r => {
      const t = (r.type || '').toLowerCase();
      return t.includes('article') || t.includes('paper') || (r.url && r.url.toLowerCase().endsWith('.pdf'));
    })
    : [];

  return (
    <Box sx={{ minHeight: '100vh', bgcolor: 'background.default', position: 'relative' }}>
      {/* Header */}
      <AppBar position="sticky" elevation={0} sx={{ bgcolor: 'primary.main', background: 'linear-gradient(135deg, var(--primary-1) 0%, var(--primary-2) 100%)' }}>
        <Toolbar>
          <School sx={{ fontSize: 32, mr: 2 }} />
          <Typography variant="h5" component="div" sx={{ flexGrow: 1, fontWeight: 'bold' }}>
            Elimu Hub
          </Typography>
          {!backendConnected && (
            <Tooltip title="Backend server is not connected. Some features may not work.">
              <Chip
                label="Offline"
                size="small"
                color="error"
                sx={{ mr: 1, bgcolor: 'rgba(255,255,255,0.2)', color: 'white' }}
              />
            </Tooltip>
          )}
          <Tooltip title="View Learning Insights">
            <IconButton
              color="inherit"
              onClick={fetchLearningInsights}
              sx={{ ml: 1 }}
            >
              <Insights />
            </IconButton>
          </Tooltip>
          <Tooltip title="Enrich Data from Open Sources">
            <IconButton
              color="inherit"
              onClick={enrichDataFromOpenSources}
              sx={{ ml: 1 }}
              disabled={loading}
            >
              <Explore />
            </IconButton>
          </Tooltip>
          {/* Auth controls */}
          {currentUser ? (
            <Box sx={{ display: 'flex', alignItems: 'center', ml: 2, gap: 1 }}>
              <IconButton color="inherit" onClick={openProfile} sx={{ p: 0 }}>
                <Avatar sx={{ bgcolor: 'secondary.main', width: 36, height: 36 }}>{currentUser[0]?.toUpperCase()}</Avatar>
              </IconButton>
              <Typography variant="body2" sx={{ ml: 0.5, cursor: 'pointer' }} onClick={openProfile}>{currentUser}</Typography>
              <Tooltip title="Admin Panel">
                <IconButton color="inherit" onClick={openAdmin} sx={{ ml: 1 }} aria-label="admin" data-cy="open-admin">
                  <MenuBook />
                </IconButton>
              </Tooltip>
              <Tooltip title="Log out">
                <IconButton color="inherit" onClick={handleLogout} sx={{ ml: 1 }}>
                  <Logout />
                </IconButton>
              </Tooltip>
            </Box>
          ) : (
            <Button color="inherit" onClick={() => openAuth('login')} sx={{ ml: 2 }}>
              Login
            </Button>
          )}
        </Toolbar>
      </AppBar>

      {/* Hero Section */}
      <Box sx={{
        background: 'linear-gradient(135deg, var(--primary-1) 0%, var(--primary-2) 100%)',
        color: 'white',
        py: 8,
        position: 'relative',
        overflow: 'hidden'
      }}>
        <Container maxWidth="lg">
          <Fade in timeout={1000}>
            <Box sx={{ textAlign: 'center', position: 'relative', zIndex: 1 }}>
              <AutoAwesome sx={{ fontSize: 60, mb: 2, opacity: 0.95 }} />
              <Typography variant="h2" component="h1" gutterBottom sx={{ fontWeight: '800', mb: 2 }}>
                Empowering Minds, Transforming Communities
              </Typography>
              <Typography variant="h6" sx={{ mb: 4, opacity: 0.95, maxWidth: '820px', mx: 'auto', lineHeight: 1.4 }}>
                Empowering individual learners with personalized AI-driven education while building stronger,
                more knowledgeable communities across Africa through locally relevant, intelligent learning paths.
              </Typography>

              {/* Decorative hero accents (controlled by CSS) */}
              <Box className="hero-decor" aria-hidden="true" />
            </Box>
          </Fade>
        </Container>
      </Box>

      {/* Authentication gate overlay — shown when the user is not authenticated */}
      {!isAuthenticated && (
        <Box sx={{ position: 'fixed', inset: 0, zIndex: 1200, display: 'flex', alignItems: 'center', justifyContent: 'center', bgcolor: 'rgba(2,6,23,0.6)' }}>
          <Paper elevation={12} sx={{ width: 'min(980px, 92%)', p: 4, borderRadius: 3, textAlign: 'center' }}>
            <Typography variant="h4" sx={{ fontWeight: 800, mb: 1 }}>
              Welcome to Elimu Hub — Sign in to continue
            </Typography>
            <Typography variant="body1" sx={{ color: 'text.secondary', mb: 3 }}>
              Create an account or sign in to get personalized learning paths, secure feedback, and save progress.
            </Typography>

            <Box sx={{ display: 'flex', gap: 2, justifyContent: 'center', mb: 2 }}>
              <Button variant="contained" size="large" onClick={() => openAuth('login')} startIcon={<AccountCircle />}>Sign in</Button>
              <Button variant="outlined" size="large" onClick={() => openAuth('register')}>Create account</Button>
            </Box>

            <Typography variant="caption" sx={{ color: 'text.secondary', display: 'block' }}>
              By signing up, you accept our terms and allow the system to store your learning preferences securely.
            </Typography>
          </Paper>
        </Box>
      )}

      {/* Main Content */}
      <Container maxWidth="lg" sx={{ py: 5 }}>
        {/* Search Section */}
        <Paper
          elevation={4}
          sx={{
            p: 4,
            mb: 4,
            borderRadius: 3,
            background: 'linear-gradient(to bottom, #ffffff 0%, #f8f9ff 100%)',
            border: '1px solid rgba(16, 185, 129, 0.08)'
          }}
        >
          <Box sx={{ display: 'flex', gap: 2, alignItems: 'flex-start', mb: 3 }}>
            <TextField
              fullWidth
              multiline
              rows={4}
              label="What would you like to learn today?"
              placeholder="Ask anything... e.g., 'Explain quantum computing and its applications in Uganda'"
              value={query}
              onChange={(e) => setQuery(e.target.value)}
              onKeyPress={handleKeyPress}
              variant="outlined"
              disabled={loading}
              sx={{
                '& .MuiOutlinedInput-root': {
                  bgcolor: 'white',
                  '&:hover': {
                    '& .MuiOutlinedInput-notchedOutline': {
                      borderColor: 'var(--primary-1)',
                    },
                  },
                },
              }}
            />
            <Button
              variant="contained"
              size="large"
              onClick={handleQuery}
              disabled={loading || !query.trim()}
              startIcon={loading ? <CircularProgress size={20} color="inherit" /> : <Send />}
              sx={{
                minWidth: 140,
                height: 'fit-content',
                py: 2,
                px: 3,
                background: 'linear-gradient(135deg, var(--primary-1) 0%, var(--primary-2) 100%)',
                '&:hover': {
                  background: 'linear-gradient(135deg, #059669 0%, #047857 100%)',
                },
                boxShadow: '0 4px 15px rgba(16, 185, 129, 0.18)'
              }}
            >
              {loading ? 'Learning...' : 'Explore'}
            </Button>
          </Box>

          {loading && (
            <Box sx={{ mt: 2 }}>
              <LinearProgress sx={{ borderRadius: 1, height: 6 }} />
              <Typography variant="body2" color="text.secondary" sx={{ mt: 1, textAlign: 'center' }}>
                Analyzing your query and finding the best learning resources...
              </Typography>
            </Box>
          )}

          {/* Example Queries */}
          {!loading && !understanding && (
            <Box sx={{ mt: 3 }}>
              <Typography variant="body2" color="text.secondary" gutterBottom>
                Try these example queries:
              </Typography>
              <Box sx={{ display: 'flex', gap: 1, flexWrap: 'wrap', mt: 1 }}>
                {exampleQueries.map((example, idx) => (
                  <Chip
                    key={idx}
                    label={example}
                    onClick={() => setQuery(example)}
                    sx={{
                      cursor: 'pointer',
                      '&:hover': { bgcolor: 'primary.light', color: 'white' }
                    }}
                    size="small"
                  />
                ))}
              </Box>
            </Box>
          )}
        </Paper>

        {error && (
          <Alert
            severity="error"
            sx={{ mb: 3, borderRadius: 2 }}
            onClose={() => setError(null)}
          >
            {error}
          </Alert>
        )}

        {/* Key Words and Direct Answers */}
        {directAnswers && (
          <Zoom in timeout={400}>
            <Paper
              elevation={3}
              sx={{
                p: 4,
                mb: 3,
                borderRadius: 3,
                bgcolor: 'white',
                border: '2px solid var(--primary-1)'
              }}
            >
              <Box sx={{ display: 'flex', alignItems: 'center', mb: 3 }}>
                <AutoAwesome sx={{ fontSize: 32, color: 'primary.main', mr: 2 }} />
                <Typography variant="h5" sx={{ fontWeight: 'bold' }}>
                  Key Words Identified & Direct Answers
                </Typography>
              </Box>

              {/* Key Words */}
              <Box sx={{ mb: 3 }}>
                <Typography variant="h6" gutterBottom sx={{ fontWeight: 'bold', mb: 2 }}>
                  Major Words in Your Question:
                </Typography>
                <Box sx={{ display: 'flex', gap: 1, flexWrap: 'wrap' }}>
                  {directAnswers.key_words && directAnswers.key_words.map((word, idx) => (
                    <Chip
                      key={idx}
                      label={word}
                      color="primary"
                      sx={{ fontWeight: 'bold', fontSize: '0.95rem' }}
                    />
                  ))}
                </Box>
                {directAnswers.technical_terms && directAnswers.technical_terms.length > 0 && (
                  <Box sx={{ mt: 2 }}>
                    <Typography variant="body2" color="text.secondary" gutterBottom>
                      Technical Terms:
                    </Typography>
                    <Box sx={{ display: 'flex', gap: 1, flexWrap: 'wrap', mt: 1 }}>
                      {directAnswers.technical_terms.map((term, idx) => (
                        <Chip
                          key={idx}
                          label={term}
                          color="secondary"
                          variant="outlined"
                        />
                      ))}
                    </Box>
                  </Box>
                )}
              </Box>

              {/* Direct Answers from Sources - Sorted by Relevance */}
              <Box>
                <Box sx={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', mb: 2 }}>
                  <Typography variant="h6" sx={{ fontWeight: 'bold' }}>
                    Direct Answers from Knowledge Sources:
                  </Typography>
                  <Chip
                    label="Sorted by Relevance"
                    color="success"
                    size="small"
                    icon={<TrendingUp />}
                  />
                </Box>
                <Grid container spacing={2}>
                  {directAnswers.answers && directAnswers.answers.map((answer, idx) => (
                    <Grid item xs={12} md={6} key={idx}>
                      <Card
                        sx={{
                          height: '100%',
                          border: '1px solid #e0e0e0',
                          '&:hover': {
                            boxShadow: 4,
                            borderColor: 'primary.main'
                          }
                        }}
                      >
                        <CardContent>
                          <Box sx={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', mb: 2 }}>
                            <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
                              <Chip
                                label={answer.source}
                                color="success"
                                sx={{ fontWeight: 'bold' }}
                              />
                              <Typography variant="caption" color="text.secondary" sx={{ fontWeight: 'bold' }}>
                                Relevance: {(answer.relevance_score * 100).toFixed(0)}%
                              </Typography>
                            </Box>
                            {idx < 2 && (
                              <Chip
                                label={idx === 0 ? "Top Match" : "Highly Relevant"}
                                size="small"
                                color="primary"
                              />
                            )}
                          </Box>
                          <Typography variant="h6" component="h3" sx={{ fontWeight: 'bold', mb: 1 }}>
                            {answer.title}
                          </Typography>
                          <Typography variant="body2" color="text.secondary" sx={{ mb: 2 }}>
                            {answer.summary}
                          </Typography>
                          <Button
                            size="small"
                            href={answer.url}
                            target="_blank"
                            rel="noopener noreferrer"
                            endIcon={<Launch />}
                            variant="contained"
                            color="primary"
                            fullWidth
                          >
                            View Content on {answer.source}
                          </Button>
                        </CardContent>
                      </Card>
                    </Grid>
                  ))}
                </Grid>
              </Box>
            </Paper>
          </Zoom>
        )}

        {/* Understanding Results */}
        {understanding && (
          <Zoom in timeout={500}>
            <Paper
              elevation={3}
              sx={{
                p: 4,
                mb: 3,
                borderRadius: 3,
                bgcolor: 'white'
              }}
            >
              <Box sx={{ display: 'flex', alignItems: 'center', mb: 3 }}>
                <Lightbulb sx={{ fontSize: 32, color: 'primary.main', mr: 2 }} />
                <Typography variant="h5" sx={{ fontWeight: 'bold' }}>
                  Understanding Your Query
                </Typography>
              </Box>
              <Grid container spacing={3}>
                <Grid item xs={12} sm={6} md={3}>
                  <Card variant="outlined" sx={{ p: 2, textAlign: 'center', bgcolor: '#f8f9ff' }}>
                    <Typography variant="body2" color="text.secondary" gutterBottom>
                      Intent
                    </Typography>
                    <Chip
                      label={understanding.intent}
                      color="primary"
                      sx={{ mt: 1, fontWeight: 'bold' }}
                    />
                    <Typography variant="caption" display="block" sx={{ mt: 1, color: 'text.secondary' }}>
                      {(understanding.intent_confidence * 100).toFixed(1)}% confidence
                    </Typography>
                  </Card>
                </Grid>
                <Grid item xs={12} sm={6} md={3}>
                  <Card variant="outlined" sx={{ p: 2, textAlign: 'center', bgcolor: '#fff5f8' }}>
                    <Typography variant="body2" color="text.secondary" gutterBottom>
                      Learning Level
                    </Typography>
                    <Chip
                      label={understanding.learning_level}
                      color="secondary"
                      sx={{ mt: 1, fontWeight: 'bold' }}
                    />
                  </Card>
                </Grid>
                {understanding.concepts.length > 0 && (
                  <Grid item xs={12} md={6}>
                    <Card variant="outlined" sx={{ p: 2, bgcolor: '#f0fff4' }}>
                      <Typography variant="body2" color="text.secondary" gutterBottom>
                        <MenuBook sx={{ fontSize: 18, verticalAlign: 'middle', mr: 0.5 }} />
                        Detected Concepts
                      </Typography>
                      <Box sx={{ mt: 1, display: 'flex', gap: 1, flexWrap: 'wrap' }}>
                        {understanding.concepts.map((concept, idx) => (
                          <Chip
                            key={idx}
                            label={concept}
                            size="small"
                            sx={{ fontWeight: 500 }}
                          />
                        ))}
                      </Box>
                    </Card>
                  </Grid>
                )}
                {understanding.requires_local_context && (
                  <Grid item xs={12}>
                    <Alert
                      icon={<LocalLibrary />}
                      severity="info"
                      sx={{ borderRadius: 2 }}
                    >
                      <strong>Local Context Detected:</strong> We'll prioritize resources with
                      Ugandan and regional relevance for your learning journey.
                    </Alert>
                  </Grid>
                )}
              </Grid>
            </Paper>
          </Zoom>
        )}

        {/* Learning Path */}
        {learningPath && learningPath.length > 0 && (
          <Zoom in timeout={700}>
            <Paper
              elevation={3}
              sx={{
                p: 4,
                mb: 3,
                borderRadius: 3,
                bgcolor: 'white'
              }}
            >
              <Box sx={{ display: 'flex', alignItems: 'center', mb: 3 }}>
                <TrendingUp sx={{ fontSize: 32, color: 'primary.main', mr: 2 }} />
                <Typography variant="h5" sx={{ fontWeight: 'bold' }}>
                  Your Personalized Learning Path
                </Typography>
              </Box>
              <Stepper orientation="vertical" sx={{ mt: 2 }}>
                {learningPath.map((stage, stageIdx) => (
                  <Step key={stageIdx} active={true} completed={stageIdx === 0}>
                    <StepLabel
                      StepIconComponent={() => (
                        <Avatar sx={{ bgcolor: 'primary.main', width: 40, height: 40 }}>
                          {stageIdx + 1}
                        </Avatar>
                      )}
                    >
                      <Typography variant="h6" sx={{ fontWeight: 'bold', mb: 0.5 }}>
                        {stage.stage.charAt(0).toUpperCase() + stage.stage.slice(1)} Stage
                      </Typography>
                      <Typography variant="body2" color="text.secondary">
                        {stage.description}
                      </Typography>
                    </StepLabel>
                    <Box sx={{ ml: 6, mb: 3 }}>
                      <Grid container spacing={2}>
                        {stage.items.map((item, itemIdx) => (
                          <Grid item xs={12} md={6} key={itemIdx}>
                            <Card
                              sx={{
                                height: '100%',
                                transition: 'transform 0.2s, box-shadow 0.2s',
                                '&:hover': {
                                  transform: 'translateY(-4px)',
                                  boxShadow: 4
                                }
                              }}
                            >
                              <CardContent>
                                <Box sx={{ display: 'flex', alignItems: 'start', mb: 2 }}>
                                  <CheckCircle sx={{ color: 'success.main', mr: 1, mt: 0.5 }} />
                                  <Typography variant="h6" component="h3" sx={{ fontWeight: 'bold', flex: 1 }}>
                                    {item.title}
                                  </Typography>
                                </Box>
                                <Box sx={{ display: 'flex', gap: 1, mb: 2, flexWrap: 'wrap' }}>
                                  <Chip
                                    icon={<MenuBook />}
                                    label={item.type}
                                    size="small"
                                    color="primary"
                                    variant="outlined"
                                  />
                                  <Chip
                                    label={item.difficulty}
                                    size="small"
                                    color="secondary"
                                  />
                                  <Chip
                                    label={item.topic}
                                    size="small"
                                    variant="outlined"
                                  />
                                  {item.source && (
                                    <Chip
                                      label={item.source}
                                      size="small"
                                      color="success"
                                      variant="outlined"
                                    />
                                  )}
                                </Box>
                                <Typography variant="body2" color="text.secondary" sx={{ mb: 2 }}>
                                  {item.description}
                                </Typography>
                                {item.local_relevance && (
                                  <Alert
                                    severity="info"
                                    sx={{ mt: 1, mb: 1 }}
                                    icon={<LocalLibrary />}
                                  >
                                    <strong>Local Relevance:</strong> {item.local_relevance}
                                  </Alert>
                                )}
                                <Box sx={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', mt: 2 }}>
                                  <Box sx={{ display: 'flex', alignItems: 'center' }}>
                                    <Star sx={{ fontSize: 16, color: 'warning.main', mr: 0.5 }} />
                                    <Typography variant="caption" color="text.secondary" sx={{ fontWeight: 'bold' }}>
                                      Relevance: {item.relevance_score ? (item.relevance_score * 100).toFixed(0) : 'N/A'}%
                                    </Typography>
                                  </Box>
                                  {item.relevance_score && item.relevance_score > 0.7 && (
                                    <Chip
                                      label="Highly Relevant"
                                      size="small"
                                      color="success"
                                    />
                                  )}
                                </Box>
                              </CardContent>
                              <CardActions sx={{ bgcolor: '#f8f9ff', justifyContent: 'space-between' }}>
                                {item.type && item.type.toLowerCase().includes('quiz') ? (
                                  <Button size="small" variant="contained" color="primary" sx={{ fontWeight: 'bold' }} onClick={() => openQuiz(item)}>
                                    Take Quiz
                                  </Button>
                                ) : (
                                  <Button
                                    size="small"
                                    href={item.url}
                                    target="_blank"
                                    rel="noopener noreferrer"
                                    endIcon={<Launch />}
                                    sx={{ fontWeight: 'bold' }}
                                    variant="contained"
                                    color="primary"
                                  >
                                    Open Link →
                                  </Button>
                                )}
                                <Box sx={{ display: 'flex', gap: 1, alignItems: 'center' }}>
                                  <Tooltip title="Helpful">
                                    <IconButton
                                      size="small"
                                      color={feedbackSubmitted[item.id] === 5 ? 'primary' : 'default'}
                                      onClick={() => submitFeedback(item.id, 5, item)}
                                    >
                                      <ThumbUp fontSize="small" />
                                    </IconButton>
                                  </Tooltip>
                                  <Tooltip title="Not helpful">
                                    <IconButton
                                      size="small"
                                      color={feedbackSubmitted[item.id] === 1 ? 'error' : 'default'}
                                      onClick={() => submitFeedback(item.id, 1, item)}
                                    >
                                      <ThumbDown fontSize="small" />
                                    </IconButton>
                                  </Tooltip>
                                </Box>
                              </CardActions>
                            </Card>
                          </Grid>
                        ))}
                      </Grid>
                    </Box>
                  </Step>
                ))}
              </Stepper>
            </Paper>
          </Zoom>
        )}

        {/* All Recommendations - Sorted by Relevance */}
        {/* Quiz Recommendations */}
        {quizzes && quizzes.length > 0 && (
          <Zoom in timeout={700}>
            <Paper elevation={2} sx={{ p: 3, mb: 3, borderRadius: 3, bgcolor: 'white' }}>
              <Box sx={{ display: 'flex', alignItems: 'center', mb: 2 }}>
                <Lightbulb sx={{ fontSize: 28, color: 'primary.main', mr: 1 }} />
                <Typography variant="h6" sx={{ fontWeight: 'bold' }}>
                  Recommended Quizzes
                </Typography>
                <Typography variant="caption" sx={{ ml: 2, color: 'text.secondary' }}>
                  Assess and reinforce learning related to your question
                </Typography>
              </Box>
              <Grid container spacing={2}>
                {quizzes.slice(0, 6).map((q, i) => (
                  <Grid item xs={12} sm={6} md={4} key={`quiz-${i}`}>
                    <Card sx={{ height: '100%', display: 'flex', flexDirection: 'column' }}>
                      <CardContent sx={{ flexGrow: 1, position: 'relative', p: 0 }}>
                        <Box className="rec-image center" sx={{ mb: 2, backgroundImage: `url(${svgThumbnail(q)})`, backgroundSize: 'cover', backgroundPosition: 'center' }} />
                        <Box sx={{ p: 2 }}>
                          <Typography variant="subtitle1" sx={{ fontWeight: 'bold' }}>{q.title}</Typography>
                          <Typography variant="body2" color="text.secondary" sx={{ mt: 1 }}>{q.description}</Typography>
                          <Box sx={{ display: 'flex', gap: 1, mt: 2, flexWrap: 'wrap' }}>
                            <Chip label={q.difficulty || 'Varied'} size="small" />
                            <Chip label={`Relevance ${(q.relevance_score * 100).toFixed(0)}%`} size="small" color="success" />
                          </Box>
                        </Box>
                      </CardContent>
                      <CardActions sx={{ bgcolor: '#f8f9ff', justifyContent: 'space-between' }}>
                        <Button size="small" variant="contained" color="primary" onClick={() => openQuiz(q)}>
                          Take Quiz
                        </Button>
                        <Box>
                          <Tooltip title="Helpful">
                            <IconButton size="small" onClick={() => submitFeedback(q.id, 5, q)}>
                              <ThumbUp fontSize="small" />
                            </IconButton>
                          </Tooltip>
                          <Tooltip title="Not helpful">
                            <IconButton size="small" onClick={() => submitFeedback(q.id, 1, q)}>
                              <ThumbDown fontSize="small" />
                            </IconButton>
                          </Tooltip>
                        </Box>
                      </CardActions>
                    </Card>
                  </Grid>
                ))}
              </Grid>
            </Paper>
          </Zoom>
        )}

        {/* Article Recommendations */}
        {articles && articles.length > 0 && (
          <Zoom in timeout={800}>
            <Paper elevation={2} sx={{ p: 3, mb: 3, borderRadius: 3, bgcolor: 'white' }}>
              <Box sx={{ display: 'flex', alignItems: 'center', mb: 2 }}>
                <MenuBook sx={{ fontSize: 28, color: 'primary.main', mr: 1 }} />
                <Typography variant="h6" sx={{ fontWeight: 'bold' }}>
                  Recommended Articles & Papers
                </Typography>
                <Typography variant="caption" sx={{ ml: 2, color: 'text.secondary' }}>
                  In-depth reads related to your question
                </Typography>
              </Box>
              <Grid container spacing={2}>
                {articles.slice(0, 6).map((a, i) => (
                  <Grid item xs={12} sm={6} md={4} key={`article-${i}`}>
                    <Card sx={{ height: '100%', display: 'flex', flexDirection: 'column' }}>
                      <CardContent sx={{ flexGrow: 1, position: 'relative', p: 0 }}>
                        <Box className="rec-image center" sx={{ mb: 2, backgroundImage: `url(${svgThumbnail(a)})`, backgroundSize: 'cover', backgroundPosition: 'center' }} />
                        <Box sx={{ p: 2 }}>
                          <Typography variant="subtitle1" sx={{ fontWeight: 'bold' }}>{a.title}</Typography>
                          <Typography variant="body2" color="text.secondary" sx={{ mt: 1 }}>{a.description}</Typography>
                          <Box sx={{ display: 'flex', gap: 1, mt: 2, flexWrap: 'wrap' }}>
                            <Chip label={a.source || 'Article'} size="small" />
                            <Chip label={`Relevance ${(a.relevance_score * 100).toFixed(0)}%`} size="small" color="success" />
                          </Box>
                        </Box>
                      </CardContent>
                      <CardActions sx={{ bgcolor: '#f8f9ff', justifyContent: 'space-between' }}>
                        <Button size="small" variant="outlined" href={a.url} target="_blank" rel="noopener noreferrer" endIcon={<Launch />}>
                          Open Article
                        </Button>
                        <Box>
                          <Tooltip title="Helpful">
                            <IconButton size="small" onClick={() => submitFeedback(a.id, 5, a)}>
                              <ThumbUp fontSize="small" />
                            </IconButton>
                          </Tooltip>
                          <Tooltip title="Not helpful">
                            <IconButton size="small" onClick={() => submitFeedback(a.id, 1, a)}>
                              <ThumbDown fontSize="small" />
                            </IconButton>
                          </Tooltip>
                        </Box>
                      </CardActions>
                    </Card>
                  </Grid>
                ))}
              </Grid>
            </Paper>
          </Zoom>
        )}

        {recommendations && recommendations.length > 0 && (
          <Zoom in timeout={900}>
            <Paper
              elevation={3}
              sx={{
                p: 4,
                borderRadius: 3,
                bgcolor: 'white'
              }}
            >
              <Box sx={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', mb: 3 }}>
                <Box sx={{ display: 'flex', alignItems: 'center' }}>
                  <Explore sx={{ fontSize: 32, color: 'primary.main', mr: 2 }} />
                  <Typography variant="h5" sx={{ fontWeight: 'bold' }}>
                    All Learning Resources ({recommendations.length})
                  </Typography>
                </Box>
                <Chip
                  label="Sorted by Relevance"
                  color="success"
                  icon={<TrendingUp />}
                  sx={{ fontWeight: 'bold' }}
                />
              </Box>
              <Grid container spacing={3}>
                {recommendations.map((rec, idx) => (
                  <Grid item xs={12} sm={6} md={4} key={idx}>
                    <Card
                      sx={{
                        height: '100%',
                        display: 'flex',
                        flexDirection: 'column',
                        transition: 'transform 0.2s, box-shadow 0.2s',
                        '&:hover': {
                          transform: 'translateY(-4px)',
                          boxShadow: 4
                        }
                      }}
                    >
                      <CardContent sx={{ flexGrow: 1, position: 'relative', p: 0 }}>
                        <Box className="rec-image center" sx={{ mb: 2, backgroundImage: `url(${svgThumbnail(rec)})`, backgroundSize: 'cover', backgroundPosition: 'center' }} />
                        <Box sx={{ p: 2 }}>
                          <Typography variant="h6" component="h3" sx={{ fontWeight: 'bold', mb: 1 }}>
                            {rec.title}
                          </Typography>
                          <Box sx={{ display: 'flex', gap: 1, mb: 2, flexWrap: 'wrap' }}>
                            <Chip label={rec.type} size="small" color="primary" variant="outlined" />
                            <Chip label={rec.difficulty} size="small" color="secondary" />
                            {rec.source && (
                              <Chip
                                label={rec.source}
                                size="small"
                                color="success"
                                variant="outlined"
                              />
                            )}
                          </Box>
                          <Typography variant="body2" color="text.secondary" sx={{ mb: 2 }}>
                            {rec.description}
                          </Typography>
                          {rec.local_relevance && (
                            <Alert severity="info" sx={{ mt: 1, mb: 1 }} icon={<LocalLibrary />}>
                              {rec.local_relevance}
                            </Alert>
                          )}
                          <Box sx={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', mt: 2 }}>
                            <Box sx={{ display: 'flex', alignItems: 'center' }}>
                              <Star sx={{ fontSize: 16, color: 'warning.main', mr: 0.5 }} />
                              <Typography variant="caption" color="text.secondary" sx={{ fontWeight: 'bold' }}>
                                Relevance: {(rec.relevance_score * 100).toFixed(0)}%
                              </Typography>
                            </Box>
                            {idx < 3 && (
                              <Chip
                                label={idx === 0 ? "Most Relevant" : idx === 1 ? "Highly Relevant" : "Very Relevant"}
                                size="small"
                                color="success"
                                sx={{ ml: 1 }}
                              />
                            )}
                          </Box>
                        </Box>
                      </CardContent>
                      <CardActions sx={{ bgcolor: '#f8f9ff', justifyContent: 'space-between' }}>
                        <Button
                          size="small"
                          href={rec.url}
                          target="_blank"
                          rel="noopener noreferrer"
                          endIcon={<Launch />}
                          sx={{ fontWeight: 'bold' }}
                          variant="contained"
                          color="primary"
                        >
                          Open Link →
                        </Button>
                        <Box sx={{ display: 'flex', gap: 1, alignItems: 'center' }}>
                          <Tooltip title="Helpful">
                            <IconButton
                              size="small"
                              color={feedbackSubmitted[rec.id] === 5 ? 'primary' : 'default'}
                              onClick={() => submitFeedback(rec.id, 5, rec)}
                            >
                              <ThumbUp fontSize="small" />
                            </IconButton>
                          </Tooltip>
                          <Tooltip title="Not helpful">
                            <IconButton
                              size="small"
                              color={feedbackSubmitted[rec.id] === 1 ? 'error' : 'default'}
                              onClick={() => submitFeedback(rec.id, 1, rec)}
                            >
                              <ThumbDown fontSize="small" />
                            </IconButton>
                          </Tooltip>
                        </Box>
                      </CardActions>
                    </Card>
                  </Grid>
                ))}
              </Grid>
            </Paper>
          </Zoom>
        )}

        {/* Learning Insights Dialog */}
        {/* Authentication Dialog */}
        <Dialog open={authDialogOpen} onClose={closeAuth} maxWidth="xs" fullWidth>
          <DialogTitle>{authMode === 'login' ? 'Sign in' : 'Create account'}</DialogTitle>
          <DialogContent>
            {!backendConnected && (
              <Alert severity="warning" sx={{ mb: 2 }}>
                <Typography variant="body2" sx={{ fontWeight: 'bold', mb: 0.5 }}>
                  Backend Connection Issue
                </Typography>
                <Typography variant="caption">
                  Cannot connect to server at {API_BASE_URL}. Please ensure the backend is running.
                </Typography>
              </Alert>
            )}
            {authError && <Alert severity="error" sx={{ mb: 1 }}>{authError}</Alert>}
            {authMode === 'register' && (
              <Alert severity="info" sx={{ mb: 2 }}>
                <Typography variant="caption">
                  Username: 3-50 characters (letters, numbers, _, -)<br />
                  Password: At least 6 characters
                </Typography>
              </Alert>
            )}
            <TextField
              autoFocus
              margin="dense"
              label="Username"
              inputProps={{ 'data-cy': 'auth-username' }}
              fullWidth
              value={authForm.username}
              onChange={(e) => setAuthForm({ ...authForm, username: e.target.value })}
              disabled={authLoading || !backendConnected}
              error={authForm.username && validateUsername(authForm.username) !== null}
              helperText={authForm.username && validateUsername(authForm.username)}
            />
            <TextField
              margin="dense"
              label="Password"
              inputProps={{ 'data-cy': 'auth-password' }}
              type="password"
              fullWidth
              value={authForm.password}
              onChange={(e) => setAuthForm({ ...authForm, password: e.target.value })}
              disabled={authLoading || !backendConnected}
              error={authForm.password && validatePassword(authForm.password) !== null}
              helperText={authForm.password && validatePassword(authForm.password)}
            />
            <Box sx={{ display: 'flex', gap: 1, mt: 2, justifyContent: 'space-between', alignItems: 'center' }}>
              <Button
                size="small"
                onClick={() => setAuthMode(authMode === 'login' ? 'register' : 'login')}
                data-cy="auth-toggle"
                disabled={authLoading}
              >
                {authMode === 'login' ? "Create an account" : "Already have an account? Sign in"}
              </Button>
              <Button
                variant="contained"
                onClick={handleAuthSubmit}
                disabled={authLoading || !backendConnected}
                data-cy="auth-submit"
              >
                {authLoading ? 'Working...' : authMode === 'login' ? 'Sign in' : 'Create'}
              </Button>
            </Box>
          </DialogContent>
        </Dialog>
        {/* Profile Dialog */}
        <Dialog open={profileOpen} onClose={() => setProfileOpen(false)} maxWidth="xs" fullWidth>
          <DialogTitle>My Profile</DialogTitle>
          <DialogContent>
            {!profileData && <Typography variant="body2">Loading…</Typography>}
            {profileData && (
              <Box sx={{ display: 'flex', gap: 2, alignItems: 'center', mb: 2 }}>
                <Avatar sx={{ bgcolor: 'primary.main', width: 56, height: 56 }}>{profileData.username?.[0]?.toUpperCase()}</Avatar>
                <Box>
                  <Typography variant="h6">{profileData.username}</Typography>
                  <Typography variant="caption" color="text.secondary">Member since {new Date(profileData.created_at).toLocaleDateString()}</Typography>
                </Box>
              </Box>
            )}
            <Box sx={{ display: 'flex', gap: 1, justifyContent: 'flex-end' }}>
              <Button onClick={() => setProfileOpen(false)}>Close</Button>
            </Box>
          </DialogContent>
        </Dialog>
        {/* Admin / Quiz Management Dialog */}
        <Dialog open={adminOpen} onClose={() => setAdminOpen(false)} maxWidth="lg" fullWidth>
          <DialogTitle>Quiz Management</DialogTitle>
          <DialogContent>
            {adminError && <Alert severity="error" sx={{ mb: 2 }}>{adminError}</Alert>}
            <Box sx={{ display: 'flex', gap: 2 }}>
              <Box sx={{ flex: 1 }}>
                <Typography variant="h6">Create new quiz</Typography>
                <TextField fullWidth label="id" sx={{ mt: 1 }} inputProps={{ 'data-cy': 'admin-id' }} value={adminForm.id} onChange={(e) => setAdminForm({ ...adminForm, id: e.target.value })} />
                <TextField fullWidth label="Title" sx={{ mt: 1 }} inputProps={{ 'data-cy': 'admin-title' }} value={adminForm.title} onChange={(e) => setAdminForm({ ...adminForm, title: e.target.value })} />
                <TextField fullWidth label="Description" sx={{ mt: 1 }} inputProps={{ 'data-cy': 'admin-desc' }} value={adminForm.description} onChange={(e) => setAdminForm({ ...adminForm, description: e.target.value })} />
                <Box sx={{ mt: 2 }}>
                  <Button variant="contained" onClick={createQuizAdmin} data-cy="admin-create">Create quiz</Button>
                </Box>
              </Box>

              <Box sx={{ flex: 2 }}>
                <Typography variant="h6">Existing quizzes</Typography>
                <Box sx={{ mt: 1 }}>
                  {adminLoading && <Typography>Loading…</Typography>}
                  {!adminLoading && adminQuizzes.length === 0 && <Typography>No quizzes found</Typography>}
                  <Grid container spacing={2} sx={{ mt: 1 }}>
                    {adminQuizzes.map((q) => (
                      <Grid item xs={12} sm={6} md={4} key={q.id}>
                        <Card>
                          <CardContent>
                            <Typography variant="subtitle1" sx={{ fontWeight: 'bold' }}>{q.title}</Typography>
                            <Typography variant="body2" color="text.secondary">{q.description}</Typography>
                          </CardContent>
                          <CardActions>
                            <Button size="small" onClick={async () => {
                              // quick edit inline: populate form for editing
                              setAdminForm({ id: q.id, title: q.title, description: q.description, questions: q.questions || [] });
                            }}>Edit</Button>
                            <Button size="small" color="error" onClick={() => deleteQuizAdmin(q.id)}>Delete</Button>
                            <Button size="small" onClick={() => openQuiz(q)}>Open Quiz</Button>
                          </CardActions>
                        </Card>
                      </Grid>
                    ))}
                  </Grid>
                </Box>
              </Box>
            </Box>
            <Box className="list-accent" />
          </DialogContent>
          <DialogActions>
            <Button onClick={() => setAdminOpen(false)}>Close</Button>
            <Button variant="contained" onClick={() => setAdminOpen(false)}>Done</Button>
          </DialogActions>
        </Dialog>
        {/* Quiz Runner Dialog */}
        <Dialog open={quizOpen} onClose={closeQuiz} maxWidth="sm" fullWidth>
          <DialogTitle>{quizData ? quizData.title : 'Quiz'}</DialogTitle>
          <DialogContent>
            {!quizData && <Typography>Loading quiz…</Typography>}
            {quizData && quizScore === null && (
              <Box sx={{ mt: 1 }}>
                <Typography variant="subtitle1" sx={{ mb: 1 }}>{quizData.questions[quizIndex].question}</Typography>
                <Box sx={{ display: 'flex', flexDirection: 'column', gap: 1, mt: 2 }}>
                  {quizData.questions[quizIndex].choices.map((c, idx) => (
                    <Button
                      key={idx}
                      variant={quizAnswers[quizData.questions[quizIndex].id] === idx ? 'contained' : 'outlined'}
                      onClick={() => selectAnswer(quizData.questions[quizIndex].id, idx)}
                    >
                      {c}
                    </Button>
                  ))}
                </Box>
                <Box sx={{ display: 'flex', justifyContent: 'space-between', mt: 3 }}>
                  <Button disabled={quizIndex === 0} onClick={() => setQuizIndex(i => Math.max(0, i - 1))}>Previous</Button>
                  {quizIndex < quizData.questions.length - 1 ? (
                    <Button onClick={() => setQuizIndex(i => Math.min(quizData.questions.length - 1, i + 1))}>Next</Button>
                  ) : (
                    <Button variant="contained" onClick={submitQuiz}>Submit</Button>
                  )}
                </Box>
              </Box>
            )}

            {quizData && quizScore && (
              <Box sx={{ mt: 2, textAlign: 'center' }}>
                <Typography variant="h5" sx={{ fontWeight: 'bold' }}>Results</Typography>
                <Typography variant="body1" sx={{ mt: 1 }}>You scored {quizScore.correct} out of {quizScore.total}</Typography>
                <Box sx={{ display: 'flex', gap: 1, justifyContent: 'center', mt: 2 }}>
                  <Button variant="outlined" onClick={() => { setQuizIndex(0); setQuizAnswers({}); setQuizScore(null); }}>Retake</Button>
                  <Button variant="contained" onClick={closeQuiz}>Close</Button>
                </Box>
              </Box>
            )}
          </DialogContent>
        </Dialog>
        <Dialog
          open={learningInsights !== null}
          onClose={() => setLearningInsights(null)}
          maxWidth="md"
          fullWidth
        >
          <DialogTitle>
            <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
              <Insights sx={{ color: 'primary.main' }} />
              Learning Insights
            </Box>
          </DialogTitle>
          <DialogContent>
            {learningInsights && (
              <Grid container spacing={3} sx={{ mt: 1 }}>
                <Grid item xs={12} sm={6}>
                  <Card variant="outlined" sx={{ p: 2 }}>
                    <Typography variant="h6" gutterBottom>Total Feedback</Typography>
                    <Typography variant="h4" color="primary">
                      {learningInsights.total_feedback_count}
                    </Typography>
                  </Card>
                </Grid>
                <Grid item xs={12} sm={6}>
                  <Card variant="outlined" sx={{ p: 2 }}>
                    <Typography variant="h6" gutterBottom>Average Rating</Typography>
                    <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
                      <Star sx={{ color: 'warning.main' }} />
                      <Typography variant="h4">
                        {learningInsights.average_rating.toFixed(1)}/5.0
                      </Typography>
                    </Box>
                  </Card>
                </Grid>
                <Grid item xs={12}>
                  <Typography variant="h6" gutterBottom>Popular Learning Level</Typography>
                  <Chip
                    label={learningInsights.popular_learning_level}
                    color="primary"
                    sx={{ fontSize: '1rem', p: 2 }}
                  />
                </Grid>
                {learningInsights.top_concepts && learningInsights.top_concepts.length > 0 && (
                  <Grid item xs={12}>
                    <Typography variant="h6" gutterBottom>Most Popular Concepts</Typography>
                    <Box sx={{ display: 'flex', gap: 1, flexWrap: 'wrap', mt: 1 }}>
                      {learningInsights.top_concepts.map((concept, idx) => (
                        <Chip key={idx} label={concept} />
                      ))}
                    </Box>
                  </Grid>
                )}
              </Grid>
            )}
          </DialogContent>
          <DialogActions>
            <Button onClick={() => setLearningInsights(null)}>Close</Button>
          </DialogActions>
        </Dialog>
      </Container>

      {/* Footer */}
      <Box sx={{ bgcolor: 'primary.main', color: 'white', py: 4, mt: 8 }}>
        <Container maxWidth="lg">
          <Grid container spacing={4}>
            <Grid item xs={12} md={6}>
              <Box sx={{ display: 'flex', alignItems: 'center', mb: 2 }}>
                <School sx={{ fontSize: 32, mr: 2 }} />
                <Typography variant="h5" sx={{ fontWeight: 'bold' }}>
                  Elimu Hub
                </Typography>
              </Box>
              <Typography variant="body2" sx={{ opacity: 0.9 }}>
                Your intelligent learning companion powered by EnoTech
              </Typography>
            </Grid>
            <Grid item xs={12} md={6}>
              <Typography variant="h6" gutterBottom>
                Features
              </Typography>
              <Typography variant="body2" sx={{ opacity: 0.9 }}>
                • AI-Powered Recommendations<br />
                • Personalized Learning Paths<br />
                • Local Context Integration<br />
                • Multi-level Learning Support
              </Typography>
            </Grid>
          </Grid>
          <Box sx={{ mt: 4, pt: 3, borderTop: '1px solid rgba(255,255,255,0.2)', textAlign: 'center' }}>
            <Typography variant="body2" sx={{ opacity: 0.8 }}>
              2025 Elimu Hub. Powered by EnoTech
            </Typography>
          </Box>
        </Container>
      </Box>
    </Box>
  );
}

export default App;
