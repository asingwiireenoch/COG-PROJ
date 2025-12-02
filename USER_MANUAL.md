# ELIMU HUB - USER MANUAL

## Table of Contents
1. [Introduction](#introduction)
2. [Getting Started](#getting-started)
3. [Features Overview](#features-overview)
4. [Using the System](#using-the-system)
5. [Authentication](#authentication)
6. [Querying the System](#querying-the-system)
7. [Understanding Results](#understanding-results)
8. [Learning Paths](#learning-paths)
9. [Admin Features](#admin-features)
10. [Troubleshooting](#troubleshooting)

---

## 1. Introduction

### What is Elimu Hub?

**Elimu Hub** is an AI-powered educational recommender system designed specifically for Ugandan students. It provides personalized learning recommendations based on your queries, understanding your intent, and connecting concepts to local applications.

### Key Features

- **Intelligent Query Understanding** - Understands what you're asking
- **Personalized Recommendations** - Tailored to your learning level
- **Local Context Integration** - Connects concepts to Ugandan applications
- **Learning Paths** - Step-by-step learning journeys
- **Direct Answers** - Quick answers with key words identified
- **Quiz System** - Test your knowledge

---

## 2. Getting Started

### Prerequisites

- Modern web browser (Chrome, Firefox, Edge, Safari)
- Internet connection
- JavaScript enabled

### Accessing Elimu Hub

1. Open your web browser
2. Navigate to: `http://localhost:3000` (if running locally)
3. The system will prompt you to sign in or create an account

### First Time Setup

1. **Create Account**
   - Click "Create account" button
   - Enter username (3-50 characters, letters, numbers, _, -)
   - Enter password (minimum 6 characters)
   - Click "Create"

2. **Sign In**
   - Enter your username and password
   - Click "Sign in"
   - You'll be redirected to the main interface

---

## 3. Features Overview

### Main Interface Components

1. **Header**
   - Elimu Hub logo
   - Connection status indicator
   - Learning insights button
   - User profile and logout

2. **Search Section**
   - Large query input box
   - "Explore" button
   - Example queries

3. **Results Display**
   - Key words identified
   - Direct answers
   - Understanding analysis
   - Learning path
   - Recommendations

---

## 4. Using the System

### Basic Query

1. **Enter Your Query**
   - Type your question in the search box
   - Examples:
     - "Explain quantum computing and show applications in Uganda"
     - "Recommend resources for learning machine learning"
     - "What is blockchain and how can it be used in supply chain management?"

2. **Click "Explore"**
   - The system will process your query
   - Wait for results (typically 1-2 seconds)

3. **Review Results**
   - Key words identified
   - Direct answers from knowledge sources
   - Understanding of your query
   - Personalized learning path
   - Recommended resources

### Advanced Queries

- **Be Specific**: More specific queries yield better results
- **Include Context**: Mention "Uganda" or local context for better relevance
- **State Your Level**: Mention "beginner" or "advanced" for appropriate resources

---

## 5. Authentication

### Creating an Account

1. Click "Create account" or "Login" button
2. Select "Create an account" option
3. Enter:
   - **Username**: 3-50 characters (letters, numbers, _, -)
   - **Password**: Minimum 6 characters
4. Click "Create"
5. You'll be automatically signed in

### Signing In

1. Click "Login" button
2. Enter your username and password
3. Click "Sign in"

### Profile Management

1. Click your avatar in the header
2. View your profile information
3. See account creation date

### Logging Out

1. Click the logout icon (door icon) in the header
2. You'll be signed out and redirected to login

---

## 6. Querying the System

### Query Types

The system understands various query types:

1. **Explanation Queries**
   - "Explain [concept]"
   - "What is [concept]?"
   - "How does [concept] work?"

2. **Recommendation Queries**
   - "Recommend resources for [topic]"
   - "Show me learning materials about [topic]"
   - "What should I learn about [topic]?"

3. **Application Queries**
   - "How can [concept] be used in [context]?"
   - "Show applications of [concept] in Uganda"
   - "What are real-world uses of [concept]?"

4. **Learning Queries**
   - "Help me learn [topic]"
   - "I want to understand [concept]"
   - "Teach me about [topic]"

### Query Best Practices

✅ **Good Queries:**
- "Explain quantum computing and show applications in Uganda"
- "Recommend beginner resources for machine learning"
- "How can blockchain be used in supply chain management?"

❌ **Poor Queries:**
- "help" (too vague)
- "stuff about computers" (not specific)
- Single words without context

---

## 7. Understanding Results

### Key Words Identified

- **Major Words**: Important terms from your query
- **Technical Terms**: Specialized vocabulary detected
- Used to understand your query intent

### Direct Answers

- **Source**: Where the answer comes from
- **Relevance Score**: How relevant (0-100%)
- **Summary**: Brief answer to your question
- **View Content**: Link to full resource

### Understanding Your Query

The system analyzes:
- **Intent**: What you want to do (Explain, Recommend, Apply, Learn)
- **Learning Level**: Beginner, Intermediate, or Advanced
- **Concepts Detected**: Key topics identified
- **Local Context**: Whether Uganda-specific content is needed

---

## 8. Learning Paths

### What is a Learning Path?

A personalized step-by-step journey through a topic, organized by difficulty and relevance.

### Learning Path Stages

1. **Foundation Stage**
   - Basic concepts
   - Prerequisites
   - Introductory resources

2. **Intermediate Stage**
   - Deeper understanding
   - Practical applications
   - Exercises and quizzes

3. **Advanced Stage**
   - Complex topics
   - Real-world projects
   - Expert resources

### Using Learning Paths

1. Review the stages
2. Click resources to open them
3. Complete quizzes to test knowledge
4. Provide feedback (thumbs up/down)

---

## 9. Admin Features

### Accessing Admin Panel

1. Sign in as an admin user
2. Click the book icon (MenuBook) in the header
3. Admin panel opens

### Managing Quizzes

**Create Quiz:**
1. Enter quiz ID
2. Enter title
3. Enter description
4. Add questions (via API or manual)
5. Click "Create quiz"

**Edit Quiz:**
1. Find quiz in list
2. Click "Edit"
3. Modify fields
4. Changes save automatically

**Delete Quiz:**
1. Find quiz in list
2. Click "Delete"
3. Confirm deletion

**Test Quiz:**
1. Click "Open Quiz" on any quiz
2. Answer questions
3. Submit to see results

---

## 10. Troubleshooting

### Common Issues

#### "Backend Connection Issue" Warning

**Problem:** Cannot connect to server

**Solutions:**
1. Ensure backend is running on port 5000
2. Check backend terminal for errors
3. Verify `http://localhost:5000` is accessible
4. Refresh the page

#### "Session Expired" Error

**Problem:** Token expired

**Solutions:**
1. Sign out and sign in again
2. Clear browser cache
3. Check system time is correct

#### Slow Response Times

**Problem:** Queries taking too long

**Solutions:**
1. Check internet connection
2. Verify backend is running
3. Try a simpler query
4. Check browser console for errors

#### No Results Returned

**Problem:** Query returns no recommendations

**Solutions:**
1. Try a more specific query
2. Check if topic exists in knowledge base
3. Try different keywords
4. Check backend logs for errors

### Getting Help

1. **Check Documentation**
   - README.md
   - SETUP.md
   - This user manual

2. **Review Error Messages**
   - Read error messages carefully
   - Check browser console (F12)
   - Review backend logs

3. **Contact Support**
   - Check project repository
   - Review issue tracker
   - Contact project maintainer

---

## Quick Reference

### Keyboard Shortcuts

- **Enter** (in query box): Submit query
- **F5**: Refresh page
- **F12**: Open browser console

### Important URLs

- Frontend: `http://localhost:3000`
- Backend API: `http://localhost:5000`
- Health Check: `http://localhost:5000/api/health`

### Example Queries

1. "Explain the basics of quantum computing and show me how it could be relevant for solving problems in Uganda"
2. "Recommend resources for learning machine learning"
3. "What is blockchain and how can it be used in supply chain management?"
4. "Help me understand artificial intelligence with local applications"

---

## Appendix: System Requirements

### Browser Compatibility

- ✅ Chrome 90+
- ✅ Firefox 88+
- ✅ Edge 90+
- ✅ Safari 14+

### Network Requirements

- Internet connection for API calls
- Backend server running on port 5000
- CORS enabled for local development

### Performance

- Average response time: 1.2 seconds
- Recommended: Broadband connection
- Works on mobile devices

---

**Last Updated:** [Current Date]  
**Version:** 1.0  
**For Technical Support:** See README.md or project repository


