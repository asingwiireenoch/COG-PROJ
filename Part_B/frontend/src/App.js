import React, { useState, useEffect } from "react";
import axios from "axios";
import {
  Box,
  Container,
  AppBar,
  Toolbar,
  Typography,
  Button,
  TextField,
  Paper,
  Alert,
  Chip,
  Avatar,
  IconButton,
  Tooltip,
  Dialog,
  DialogTitle,
  DialogContent,
  DialogActions,
  Card,
  CardContent,
  CardActions,
  Grid,
  Stepper,
  Step,
  StepLabel,
  LinearProgress,
  CircularProgress,
  Fade,
  Zoom
} from '@mui/material';
import {
  Send,
  School,
  LocalLibrary,
  TrendingUp,
  MenuBook,
  AutoAwesome,
  Lightbulb,
  Explore,
  Insights,
  Logout,
  AccountCircle,
  Star,
  ThumbUp,
  ThumbDown,
  CheckCircle,
  Launch,
  PlayCircle,
  Article,
  VideoLibrary,
  Book,
  Description,
  Link as LinkIcon,
} from "@mui/icons-material";
import { createTheme, ThemeProvider } from "@mui/material/styles";
import "./App.css";

// -------------------- CONFIG --------------------
const API_BASE_URL = "http://localhost:5000"; // Change if needed
const theme = createTheme({
  palette: {
    primary: {
      main: "#2563eb",
      light: "#3b82f6",
      dark: "#1e40af",
      contrastText: "#ffffff"
    },
    secondary: {
      main: "#10b981",
      light: "#34d399",
      dark: "#059669",
      contrastText: "#ffffff"
    },
    background: {
      default: "#f8fafc",
      paper: "#ffffff"
    },
    text: {
      primary: "#0f172a",
      secondary: "#475569"
    }
  },
  typography: {
    fontFamily: "'Inter', 'Poppins', system-ui, sans-serif",
    h1: {
      fontFamily: "'Merriweather', serif",
      fontWeight: 700,
      letterSpacing: "-0.02em"
    },
    h2: {
      fontFamily: "'Merriweather', serif",
      fontWeight: 700,
      letterSpacing: "-0.02em"
    },
    h3: {
      fontFamily: "'Poppins', sans-serif",
      fontWeight: 600
    },
    button: {
      fontFamily: "'Poppins', sans-serif",
      fontWeight: 600,
      textTransform: "none"
    }
  },
  shape: {
    borderRadius: 12
  }
});

// -------------------- MAIN APP --------------------
function App() {
  // Simple authentication state (optional - can be disabled)
  const [showLogin, setShowLogin] = useState(false);
  const [username, setUsername] = useState(localStorage.getItem('username') || '');
  const [loginForm, setLoginForm] = useState({ username: '', password: '' });

  // Backend connection state
  const [backendConnected, setBackendConnected] = useState(true);

  // Main UI state
  const [query, setQuery] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [understanding, setUnderstanding] = useState(null);
  const [learningPath, setLearningPath] = useState(null);
  const [recommendations, setRecommendations] = useState(null);
  const [directAnswers, setDirectAnswers] = useState(null);

  // Quiz state
  const [quizOpen, setQuizOpen] = useState(false);
  const [quizData, setQuizData] = useState(null);
  const [quizIndex, setQuizIndex] = useState(0);
  const [quizAnswers, setQuizAnswers] = useState({});
  const [quizScore, setQuizScore] = useState(null);

  // Admin & others
  const [adminOpen, setAdminOpen] = useState(false);
  const [dashboardOpen, setDashboardOpen] = useState(false);
  const [learningInsights, setLearningInsights] = useState(null);

  // Simple login handler (optional - system works without login)
  const handleSimpleLogin = async () => {
    try {
      const response = await axios.post(`${API_BASE_URL}/api/auth/login`, {
        username: loginForm.username,
        password: loginForm.password
      }, { withCredentials: true });

      if (response.data.access_token) {
        localStorage.setItem('access_token', response.data.access_token);
        localStorage.setItem('username', loginForm.username);
        setUsername(loginForm.username);
        setShowLogin(false);
        setLoginForm({ username: '', password: '' });
      }
    } catch (err) {
      alert(err.response?.data?.error || 'Login failed');
    }
  };

  // Simple logout
  const handleSimpleLogout = () => {
    localStorage.removeItem('access_token');
    localStorage.removeItem('username');
    setUsername('');
  };

  const handleQuery = async () => {
    if (!query.trim()) return;
    setLoading(true);
    setError(null);
    setUnderstanding(null);
    setLearningPath(null);
    setRecommendations(null);
    setDirectAnswers(null);

    try {
      // Get understanding and recommendations
      const res = await axios.post(`${API_BASE_URL}/api/query`, { query });
      setUnderstanding(res.data);

      // Get comprehensive answers with videos, courses, articles, papers, and references
      const answerRes = await axios.post(`${API_BASE_URL}/api/answer`, { query });
      setDirectAnswers(answerRes.data);

      // Get recommendations
      if (res.data.embedding) {
        const recRes = await axios.post(`${API_BASE_URL}/api/recommend`, {
          query: query,
          embedding: res.data.embedding,
          concepts: res.data.concepts || [],
          requires_local_context: res.data.requires_local_context || false,
          learning_level: res.data.learning_level || 'intermediate'
        });
        setRecommendations(recRes.data.recommendations);
        setLearningPath(recRes.data.learning_path);
      }
    } catch (err) {
      setError(err.response?.data?.error || "Failed to process query");
    } finally {
      setLoading(false);
    }
  };

  const openQuiz = async (rec) => {
    try {
      let qdata = null;
      if (rec.id) {
        const res = await axios.get(`${API_BASE_URL}/api/quizzes/${rec.id}`);
        qdata = res.data;
      } else if (rec.quiz) {
        qdata = rec.quiz;
      }

      if (!qdata && rec.url) {
        window.open(rec.url, "_blank", "noopener");
        return;
      }

      setQuizData(qdata);
      setQuizIndex(0);
      setQuizAnswers({});
      setQuizScore(null);
      setQuizOpen(true);
    } catch (err) {
      console.error(err);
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
    setQuizAnswers((prev) => ({ ...prev, [questionId]: choiceIndex }));
  };

  const submitQuiz = async () => {
    if (!quizData) return;

    const answers = {};
    for (const q of quizData.questions || []) {
      const userChoice = quizAnswers[q.id];
      const options = q.options || q.choices || [];
      answers[q.id] = options[userChoice] || userChoice;
    }

    try {
      const res = await axios.post(`${API_BASE_URL}/api/quizzes/${quizData.id}/submit`, { answers });
      setQuizScore(res.data);
    } catch (err) {
      setQuizScore({ error: "Failed to submit quiz" });
    }
  };

  const exampleQueries = [
    "Explain the basics of quantum computing and show me how it could be relevant for solving problems in Uganda",
    "Recommend resources for learning machine learning",
    "What is blockchain and how can it be used in supply chain management?",
    "Help me understand artificial intelligence with local applications",
  ];

  // -------------------- RENDER --------------------
  return (
    <ThemeProvider theme={theme}>
      <Box sx={{ minHeight: "100vh", bgcolor: "background.default" }}>
        {/* Header */}
        <AppBar position="sticky" elevation={0} sx={{ bgcolor: "primary.main" }}>
          <Toolbar>
            <School sx={{ fontSize: 32, mr: 2 }} />
            <Typography variant="h5" sx={{ flexGrow: 1, fontWeight: "bold" }}>
              Elimu Hub
            </Typography>

            {username && (
              <Chip
                icon={<AccountCircle />}
                label={username}
                sx={{ mr: 2, bgcolor: "rgba(255, 255, 255, 0.2)", color: "white" }}
              />
            )}

            {username ? (
              <>
                <Chip
                  icon={<AccountCircle />}
                  label={username}
                  sx={{ mr: 2, bgcolor: "rgba(255, 255, 255, 0.2)", color: "white" }}
                />
                <Tooltip title="Logout">
                  <IconButton color="inherit" onClick={handleSimpleLogout}>
                    <Logout />
                  </IconButton>
                </Tooltip>
              </>
            ) : (
              <Tooltip title="Login (Optional)">
                <IconButton color="inherit" onClick={() => setShowLogin(true)}>
                  <AccountCircle />
                </IconButton>
              </Tooltip>
            )}

            {!backendConnected && (
              <Chip label="Offline" color="error" size="small" sx={{ mr: 2 }} />
            )}
          </Toolbar>
        </AppBar>

        {/* Hero */}
        <Box
          sx={{
            background: "linear-gradient(135deg, #2563eb 0%, #1e40af 50%, #1e3a8a 100%)",
            color: "white",
            py: { xs: 8, md: 12 },
            textAlign: "center",
            position: "relative",
            overflow: "hidden"
          }}
        >
          {/* Decorative Background Elements */}
          <Box
            sx={{
              position: "absolute",
              top: "-20%",
              right: "-10%",
              width: "600px",
              height: "600px",
              background: "radial-gradient(circle, rgba(255, 255, 255, 0.1) 0%, transparent 70%)",
              borderRadius: "50%",
              filter: "blur(60px)",
              zIndex: 0
            }}
          />
          <Box
            sx={{
              position: "absolute",
              bottom: "-15%",
              left: "-5%",
              width: "500px",
              height: "500px",
              background: "radial-gradient(circle, rgba(255, 255, 255, 0.08) 0%, transparent 70%)",
              borderRadius: "50%",
              filter: "blur(50px)",
              zIndex: 0
            }}
          />

          <Container maxWidth="lg" sx={{ position: "relative", zIndex: 1 }}>
            <School sx={{ fontSize: { xs: 48, md: 64 }, mb: 3, opacity: 0.95 }} />
            <Typography
              variant="h2"
              gutterBottom
              fontWeight="bold"
              sx={{
                fontSize: { xs: "2rem", md: "3rem" },
                mb: 2,
                textShadow: "0 4px 12px rgba(0, 0, 0, 0.2)"
              }}
            >
              Empowering Minds, Transforming Communities
            </Typography>
            <Typography
              variant="h5"
              sx={{
                fontSize: { xs: "1rem", md: "1.25rem" },
                opacity: 0.95,
                maxWidth: "800px",
                mx: "auto",
                lineHeight: 1.6,
                fontWeight: 400
              }}
            >
              Discover Your Learning Path: Connect Knowledge to Real-World Impact in Uganda
            </Typography>
            <Box sx={{ mt: 4, display: "flex", gap: 2, justifyContent: "center", flexWrap: "wrap" }}>
              <Chip
                label="Personalized Learning"
                sx={{ bgcolor: "rgba(255, 255, 255, 0.2)", color: "white", fontWeight: 600 }}
              />
              <Chip
                label="Local Context"
                sx={{ bgcolor: "rgba(255, 255, 255, 0.2)", color: "white", fontWeight: 600 }}
              />
              <Chip
                label="Expert Resources"
                sx={{ bgcolor: "rgba(255, 255, 255, 0.2)", color: "white", fontWeight: 600 }}
              />
            </Box>
          </Container>
        </Box>


        {/* Main Content */}
        <Container maxWidth="lg" sx={{ py: 6 }}>
          {/* Quantum Quiz Button */}
          <Box textAlign="center" mb={6}>
            <Button
              variant="contained"
              color="secondary"
              size="large"
              onClick={async () => {
                try {
                  const res = await axios.get(`${API_BASE_URL}/api/quizzes/1`);
                  setQuizData(res.data);
                  setQuizOpen(true);
                } catch (err) {
                  setError("Could not load quantum quiz");
                }
              }}
            >
              Take Quantum Computing Quiz
            </Button>
          </Box>

          {/* Query Input */}
          <Paper elevation={3} sx={{ p: 4, borderRadius: 3 }}>
            <TextField
              fullWidth
              multiline
              rows={4}
              label="What would you like to learn today?"
              value={query}
              onChange={(e) => setQuery(e.target.value)}
              onKeyPress={(e) => e.key === "Enter" && !e.shiftKey && handleQuery()}
              disabled={loading}
            />
            <Box sx={{ mt: 3, textAlign: "center" }}>
              <Button
                variant="contained"
                size="large"
                onClick={handleQuery}
                disabled={loading || !query.trim()}
                startIcon={loading ? <CircularProgress size={20} /> : <Send />}
              >
                {loading ? "Thinking..." : "Explore"}
              </Button>
            </Box>

            {/* Example Queries */}
            <Box sx={{ mt: 3 }}>
              <Typography variant="body2" color="text.secondary">
                Try:
              </Typography>
              <Box sx={{ display: "flex", gap: 1, flexWrap: "wrap", mt: 1 }}>
                {exampleQueries.map((ex, i) => (
                  <Chip key={i} label={ex} onClick={() => setQuery(ex)} sx={{ cursor: "pointer" }} />
                ))}
              </Box>
            </Box>
          </Paper>

          {error && <Alert severity="error" sx={{ mt: 3 }}>{error}</Alert>}

          {/* Results Display */}
          {directAnswers && (
            <Box sx={{ mt: 4 }}>
              {/* Key Words */}
              {directAnswers.key_words && directAnswers.key_words.length > 0 && (
                <Paper elevation={2} sx={{ p: 2, mb: 3 }}>
                  <Typography variant="h6" gutterBottom>
                    <Lightbulb sx={{ mr: 1, verticalAlign: 'middle' }} />
                    Key Words Identified
                  </Typography>
                  <Box sx={{ display: 'flex', gap: 1, flexWrap: 'wrap', mt: 1 }}>
                    {directAnswers.key_words.map((word, i) => (
                      <Chip key={i} label={word} color="primary" variant="outlined" />
                    ))}
                  </Box>
                </Paper>
              )}

              {/* Videos Section */}
              {directAnswers.videos && directAnswers.videos.length > 0 && (
                <Paper elevation={2} sx={{ p: 3, mb: 3 }}>
                  <Typography variant="h5" gutterBottom sx={{ display: 'flex', alignItems: 'center' }}>
                    <VideoLibrary sx={{ mr: 1, color: 'error.main' }} />
                    Video Tutorials ({directAnswers.total_videos || directAnswers.videos.length})
                  </Typography>
                  <Grid container spacing={2} sx={{ mt: 1 }}>
                    {directAnswers.videos.map((video, i) => (
                      <Grid item xs={12} sm={6} md={4} key={i}>
                        <Card sx={{ height: '100%', cursor: 'pointer' }} onClick={() => window.open(video.url, '_blank')}>
                          <CardContent>
                            <Box sx={{ display: 'flex', alignItems: 'center', mb: 1 }}>
                              <PlayCircle sx={{ mr: 1, color: 'error.main' }} />
                              <Typography variant="subtitle2" color="text.secondary">
                                {video.source}
                              </Typography>
                            </Box>
                            <Typography variant="h6" gutterBottom>
                              {video.title}
                            </Typography>
                            <Typography variant="body2" color="text.secondary">
                              {video.summary}
                            </Typography>
                            <Chip
                              label={`Relevance: ${(video.relevance_score * 100).toFixed(0)}%`}
                              size="small"
                              sx={{ mt: 1 }}
                              color="primary"
                            />
                          </CardContent>
                          <CardActions>
                            <Button size="small" startIcon={<Launch />} onClick={(e) => { e.stopPropagation(); window.open(video.url, '_blank'); }}>
                              Watch Video
                            </Button>
                          </CardActions>
                        </Card>
                      </Grid>
                    ))}
                  </Grid>
                </Paper>
              )}

              {/* Courses Section */}
              {directAnswers.courses && directAnswers.courses.length > 0 && (
                <Paper elevation={2} sx={{ p: 3, mb: 3 }}>
                  <Typography variant="h5" gutterBottom sx={{ display: 'flex', alignItems: 'center' }}>
                    <School sx={{ mr: 1, color: 'primary.main' }} />
                    Online Courses ({directAnswers.total_courses || directAnswers.courses.length})
                  </Typography>
                  <Grid container spacing={2} sx={{ mt: 1 }}>
                    {directAnswers.courses.map((course, i) => (
                      <Grid item xs={12} sm={6} md={4} key={i}>
                        <Card sx={{ height: '100%', cursor: 'pointer' }} onClick={() => window.open(course.url, '_blank')}>
                          <CardContent>
                            <Box sx={{ display: 'flex', alignItems: 'center', mb: 1 }}>
                              <Book sx={{ mr: 1, color: 'primary.main' }} />
                              <Typography variant="subtitle2" color="text.secondary">
                                {course.source}
                              </Typography>
                            </Box>
                            <Typography variant="h6" gutterBottom>
                              {course.title}
                            </Typography>
                            <Typography variant="body2" color="text.secondary">
                              {course.summary}
                            </Typography>
                          </CardContent>
                          <CardActions>
                            <Button size="small" startIcon={<Launch />} onClick={(e) => { e.stopPropagation(); window.open(course.url, '_blank'); }}>
                              View Course
                            </Button>
                          </CardActions>
                        </Card>
                      </Grid>
                    ))}
                  </Grid>
                </Paper>
              )}

              {/* Articles Section */}
              {directAnswers.articles && directAnswers.articles.length > 0 && (
                <Paper elevation={2} sx={{ p: 3, mb: 3 }}>
                  <Typography variant="h5" gutterBottom sx={{ display: 'flex', alignItems: 'center' }}>
                    <Article sx={{ mr: 1, color: 'info.main' }} />
                    Articles & Resources ({directAnswers.total_articles || directAnswers.articles.length})
                  </Typography>
                  <Grid container spacing={2} sx={{ mt: 1 }}>
                    {directAnswers.articles.map((article, i) => (
                      <Grid item xs={12} sm={6} md={4} key={i}>
                        <Card sx={{ height: '100%', cursor: 'pointer' }} onClick={() => window.open(article.url, '_blank')}>
                          <CardContent>
                            <Box sx={{ display: 'flex', alignItems: 'center', mb: 1 }}>
                              <Article sx={{ mr: 1, color: 'info.main' }} />
                              <Typography variant="subtitle2" color="text.secondary">
                                {article.source}
                              </Typography>
                            </Box>
                            <Typography variant="h6" gutterBottom>
                              {article.title}
                            </Typography>
                            <Typography variant="body2" color="text.secondary">
                              {article.summary}
                            </Typography>
                            {article.relevance_score && (
                              <Chip
                                label={`Relevance: ${(article.relevance_score * 100).toFixed(0)}%`}
                                size="small"
                                sx={{ mt: 1 }}
                                color="info"
                              />
                            )}
                          </CardContent>
                          <CardActions>
                            <Button size="small" startIcon={<Launch />} onClick={(e) => { e.stopPropagation(); window.open(article.url, '_blank'); }}>
                              Read Article
                            </Button>
                          </CardActions>
                        </Card>
                      </Grid>
                    ))}
                  </Grid>
                </Paper>
              )}

              {/* Research Papers Section */}
              {directAnswers.papers && directAnswers.papers.length > 0 && (
                <Paper elevation={2} sx={{ p: 3, mb: 3 }}>
                  <Typography variant="h5" gutterBottom sx={{ display: 'flex', alignItems: 'center' }}>
                    <Description sx={{ mr: 1, color: 'secondary.main' }} />
                    Research Papers ({directAnswers.total_papers || directAnswers.papers.length})
                  </Typography>
                  <Grid container spacing={2} sx={{ mt: 1 }}>
                    {directAnswers.papers.map((paper, i) => (
                      <Grid item xs={12} sm={6} md={4} key={i}>
                        <Card sx={{ height: '100%', cursor: 'pointer' }} onClick={() => window.open(paper.url, '_blank')}>
                          <CardContent>
                            <Box sx={{ display: 'flex', alignItems: 'center', mb: 1 }}>
                              <Description sx={{ mr: 1, color: 'secondary.main' }} />
                              <Typography variant="subtitle2" color="text.secondary">
                                {paper.source}
                              </Typography>
                            </Box>
                            <Typography variant="h6" gutterBottom>
                              {paper.title}
                            </Typography>
                            <Typography variant="body2" color="text.secondary">
                              {paper.summary}
                            </Typography>
                          </CardContent>
                          <CardActions>
                            <Button size="small" startIcon={<Launch />} onClick={(e) => { e.stopPropagation(); window.open(paper.url, '_blank'); }}>
                              Read Paper
                            </Button>
                          </CardActions>
                        </Card>
                      </Grid>
                    ))}
                  </Grid>
                </Paper>
              )}

              {/* References Section */}
              {directAnswers.references && directAnswers.references.length > 0 && (
                <Paper elevation={2} sx={{ p: 3, mb: 3 }}>
                  <Typography variant="h5" gutterBottom sx={{ display: 'flex', alignItems: 'center' }}>
                    <LinkIcon sx={{ mr: 1, color: 'text.secondary' }} />
                    References & Citations ({directAnswers.total_references || directAnswers.references.length})
                  </Typography>
                  <Box sx={{ mt: 2 }}>
                    {directAnswers.references.map((ref, i) => (
                      <Card key={i} sx={{ mb: 1, cursor: 'pointer' }} onClick={() => ref.url && window.open(ref.url, '_blank')}>
                        <CardContent sx={{ py: 1.5 }}>
                          <Box sx={{ display: 'flex', alignItems: 'start' }}>
                            <LinkIcon sx={{ mr: 1, mt: 0.5, color: 'text.secondary' }} />
                            <Box sx={{ flex: 1 }}>
                              <Typography variant="body2" fontWeight="medium">
                                {ref.title}
                              </Typography>
                              {ref.url && (
                                <Typography variant="caption" color="text.secondary" sx={{ wordBreak: 'break-all' }}>
                                  {ref.url}
                                </Typography>
                              )}
                            </Box>
                            {ref.url && (
                              <Button size="small" startIcon={<Launch />} onClick={(e) => { e.stopPropagation(); window.open(ref.url, '_blank'); }}>
                                Open
                              </Button>
                            )}
                          </Box>
                        </CardContent>
                      </Card>
                    ))}
                  </Box>
                </Paper>
              )}

              {/* Summary */}
              <Paper elevation={1} sx={{ p: 2, mt: 3, bgcolor: 'primary.light', color: 'primary.contrastText' }}>
                <Typography variant="body1">
                  <strong>Found {directAnswers.total_sources || 0} resources</strong> from multiple sources:
                  {directAnswers.total_videos > 0 && ` ${directAnswers.total_videos} videos,`}
                  {directAnswers.total_courses > 0 && ` ${directAnswers.total_courses} courses,`}
                  {directAnswers.total_articles > 0 && ` ${directAnswers.total_articles} articles,`}
                  {directAnswers.total_papers > 0 && ` ${directAnswers.total_papers} papers,`}
                  {directAnswers.total_references > 0 && ` ${directAnswers.total_references} references`}
                </Typography>
              </Paper>
            </Box>
          )}
        </Container>


        {/* Quiz Dialog */}
        <Dialog open={quizOpen} onClose={closeQuiz} maxWidth="sm" fullWidth>
          <DialogTitle>{quizData?.title || "Quiz"}</DialogTitle>
          <DialogContent>
            {quizData && quizScore === null && (
              <>
                <Box sx={{ mb: 2 }}>
                  <Typography variant="caption" color="text.secondary">
                    Question {quizIndex + 1} of {quizData.questions.length}
                  </Typography>
                  <Typography variant="h6" gutterBottom sx={{ mt: 1 }}>
                    {quizData.questions[quizIndex]?.question}
                  </Typography>
                </Box>
                {(quizData.questions[quizIndex]?.options || quizData.questions[quizIndex]?.choices || []).map((choice, i) => (
                  <Button
                    key={i}
                    fullWidth
                    variant={quizAnswers[quizData.questions[quizIndex].id] === i ? "contained" : "outlined"}
                    onClick={() => selectAnswer(quizData.questions[quizIndex].id, i)}
                    sx={{ my: 1 }}
                  >
                    {choice}
                  </Button>
                ))}
                <Box sx={{ mt: 4, display: "flex", justifyContent: "space-between" }}>
                  <Button disabled={quizIndex === 0} onClick={() => setQuizIndex((i) => i - 1)}>
                    Previous
                  </Button>
                  {quizIndex === quizData.questions.length - 1 ? (
                    <Button variant="contained" onClick={submitQuiz}>
                      Submit Quiz
                    </Button>
                  ) : (
                    <Button onClick={() => setQuizIndex((i) => i + 1)}>Next</Button>
                  )}
                </Box>
              </>
            )}

            {quizScore && !quizScore.error && (
              <Box>
                {/* Score Summary */}
                <Box textAlign="center" sx={{ mb: 4 }}>
                  <Typography variant="h4" gutterBottom sx={{ fontWeight: 'bold' }}>
                    Your Score: {quizScore.score}/{quizScore.total}
                  </Typography>
                  <Typography variant="h5" color="primary" gutterBottom>
                    {quizScore.percentage}% - {quizScore.grade}
                  </Typography>

                  {/* Progress Bar */}
                  <Box sx={{ mt: 2, mb: 2 }}>
                    <LinearProgress
                      variant="determinate"
                      value={quizScore.percentage}
                      sx={{ height: 20, borderRadius: 1 }}
                      color={quizScore.percentage >= 70 ? 'success' : quizScore.percentage >= 50 ? 'warning' : 'error'}
                    />
                  </Box>

                  {/* Summary Stats */}
                  <Box sx={{ display: 'flex', justifyContent: 'center', gap: 3, mt: 3 }}>
                    <Box textAlign="center">
                      <Typography variant="h6" color="success.main">
                        {quizScore.correct_answers || 0}
                      </Typography>
                      <Typography variant="body2" color="text.secondary">
                        Correct
                      </Typography>
                    </Box>
                    <Box textAlign="center">
                      <Typography variant="h6" color="error.main">
                        {quizScore.incorrect_answers || 0}
                      </Typography>
                      <Typography variant="body2" color="text.secondary">
                        Incorrect
                      </Typography>
                    </Box>
                    {quizScore.unanswered > 0 && (
                      <Box textAlign="center">
                        <Typography variant="h6" color="text.secondary">
                          {quizScore.unanswered}
                        </Typography>
                        <Typography variant="body2" color="text.secondary">
                          Unanswered
                        </Typography>
                      </Box>
                    )}
                  </Box>
                </Box>

                {/* Detailed Question Results */}
                {quizScore.question_results && quizScore.question_results.length > 0 && (
                  <Box sx={{ mt: 4 }}>
                    <Typography variant="h6" gutterBottom>
                      Detailed Results:
                    </Typography>
                    {quizScore.question_results.map((result, idx) => (
                      <Card
                        key={idx}
                        sx={{
                          mb: 2,
                          border: result.is_correct ? '2px solid #10b981' : '2px solid #ef4444',
                          bgcolor: result.is_correct ? 'rgba(16, 185, 129, 0.05)' : 'rgba(239, 68, 68, 0.05)'
                        }}
                      >
                        <CardContent>
                          <Box sx={{ display: 'flex', alignItems: 'start', mb: 1 }}>
                            {result.is_correct ? (
                              <CheckCircle sx={{ color: 'success.main', mr: 1, mt: 0.5 }} />
                            ) : (
                              <Typography sx={{ color: 'error.main', mr: 1, fontWeight: 'bold' }}>✗</Typography>
                            )}
                            <Typography variant="h6" sx={{ flex: 1 }}>
                              Question {idx + 1}: {result.question}
                            </Typography>
                          </Box>

                          <Box sx={{ ml: 4, mt: 1 }}>
                            <Typography variant="body2" color="text.secondary">
                              <strong>Your Answer:</strong> {result.user_answer}
                            </Typography>
                            {!result.is_correct && (
                              <Typography variant="body2" color="success.main" sx={{ mt: 0.5 }}>
                                <strong>Correct Answer:</strong> {result.correct_answer}
                              </Typography>
                            )}
                            {result.explanation && (
                              <Paper elevation={0} sx={{ mt: 1, p: 1.5, bgcolor: 'rgba(0, 0, 0, 0.02)' }}>
                                <Typography variant="body2">
                                  <strong>Explanation:</strong> {result.explanation}
                                </Typography>
                              </Paper>
                            )}
                          </Box>
                        </CardContent>
                      </Card>
                    ))}
                  </Box>
                )}

                <Box textAlign="center" sx={{ mt: 4 }}>
                  <Button variant="contained" onClick={closeQuiz} size="large">
                    Close Quiz
                  </Button>
                </Box>
              </Box>
            )}

            {quizScore && quizScore.error && (
              <Box textAlign="center">
                <Alert severity="error" sx={{ mb: 2 }}>
                  {quizScore.error}
                </Alert>
                <Button variant="contained" onClick={closeQuiz}>
                  Close
                </Button>
              </Box>
            )}
          </DialogContent>
        </Dialog>

        {/* Simple Login Dialog - Optional */}
        <Dialog open={showLogin} onClose={() => setShowLogin(false)} maxWidth="sm" fullWidth>
          <DialogTitle>
            <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
              <School color="primary" />
              <Typography variant="h6">Login to Elimu Hub</Typography>
            </Box>
          </DialogTitle>
          <DialogContent>
            <Box sx={{ pt: 2 }}>
              <TextField
                fullWidth
                label="Username"
                value={loginForm.username}
                onChange={(e) => setLoginForm({ ...loginForm, username: e.target.value })}
                margin="normal"
                autoFocus
              />
              <TextField
                fullWidth
                label="Password"
                type="password"
                value={loginForm.password}
                onChange={(e) => setLoginForm({ ...loginForm, password: e.target.value })}
                margin="normal"
                onKeyPress={(e) => {
                  if (e.key === 'Enter') {
                    handleSimpleLogin();
                  }
                }}
              />
              <Typography variant="caption" color="text.secondary" sx={{ mt: 2, display: 'block' }}>
                Note: Login is optional. You can use the system without logging in.
              </Typography>
            </Box>
          </DialogContent>
          <DialogActions>
            <Button onClick={() => setShowLogin(false)}>Cancel</Button>
            <Button
              variant="contained"
              onClick={handleSimpleLogin}
              disabled={!loginForm.username || !loginForm.password}
            >
              Login
            </Button>
          </DialogActions>
        </Dialog>
      </Box>
    </ThemeProvider>
  );
}

export default App;