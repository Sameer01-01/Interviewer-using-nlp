// AI Interviewer Frontend Application
// API Configuration
const API_BASE_URL = 'http://localhost:8000';

// Application State
let state = {
    sessionId: null,
    questions: [],
    currentQuestionIndex: 0,
    answers: [],
    mediaRecorder: null,
    audioChunks: [],
    isRecording: false,
    recognition: null,
    liveTranscript: ''
};

// DOM Elements
const setupScreen = document.getElementById('setupScreen');
const interviewScreen = document.getElementById('interviewScreen');
const reportScreen = document.getElementById('reportScreen');
const setupForm = document.getElementById('setupForm');
const setupLoading = document.getElementById('setupLoading');
const setupError = document.getElementById('setupError');
const interviewError = document.getElementById('interviewError');

// Initialize application
document.addEventListener('DOMContentLoaded', () => {
    setupForm.addEventListener('submit', handleSetupSubmit);
    document.getElementById('recordBtn').addEventListener('click', toggleRecording);
    document.getElementById('submitBtn').addEventListener('click', handleSubmitAnswer);
    document.getElementById('nextBtn').addEventListener('click', handleNextQuestion);
    document.getElementById('restartBtn').addEventListener('click', restartInterview);
    
    // Initialize speech recognition
    initializeSpeechRecognition();
});

// Initialize Web Speech API for live transcription
function initializeSpeechRecognition() {
    const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
    
    if (!SpeechRecognition) {
        console.warn('Speech recognition not supported in this browser');
        return;
    }
    
    state.recognition = new SpeechRecognition();
    state.recognition.continuous = true;
    state.recognition.interimResults = true;
    state.recognition.lang = 'en-US';
    
    state.recognition.onresult = (event) => {
        let interimTranscript = '';
        let finalTranscript = '';
        
        for (let i = event.resultIndex; i < event.results.length; i++) {
            const transcript = event.results[i][0].transcript;
            if (event.results[i].isFinal) {
                finalTranscript += transcript + ' ';
            } else {
                interimTranscript += transcript;
            }
        }
        
        // Update live transcript
        if (finalTranscript) {
            state.liveTranscript += finalTranscript;
        }
        
        const liveTranscriptElement = document.getElementById('liveTranscript');
        if (liveTranscriptElement) {
            const displayText = state.liveTranscript + interimTranscript;
            liveTranscriptElement.innerHTML = displayText || '<span class="text-gray-400 italic">Your speech will appear here...</span>';
        }
    };
    
    state.recognition.onerror = (event) => {
        console.error('Speech recognition error:', event.error);
    };
}

// Handle setup form submission
async function handleSetupSubmit(e) {
    e.preventDefault();
    
    const formData = new FormData(setupForm);
    const jobRole = formData.get('jobRole');
    const experience = formData.get('experience');
    const numQuestions = parseInt(formData.get('numQuestions'));

    // Show loading state
    setupForm.classList.add('hidden');
    setupLoading.classList.remove('hidden');
    setupError.classList.add('hidden');

    try {
        const response = await fetch(`${API_BASE_URL}/generate-questions`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                job_role: jobRole,
                experience: experience,
                num_questions: numQuestions
            })
        });

        if (!response.ok) {
            throw new Error('Failed to generate questions');
        }

        const data = await response.json();
        state.sessionId = data.session_id;
        state.questions = data.questions;
        state.currentQuestionIndex = 0;
        state.answers = [];

        // Switch to interview screen
        setupScreen.classList.add('hidden');
        interviewScreen.classList.remove('hidden');
        displayCurrentQuestion();

    } catch (error) {
        console.error('Error:', error);
        setupError.textContent = `Error: ${error.message}. Make sure the backend server is running on ${API_BASE_URL}`;
        setupError.classList.remove('hidden');
        setupForm.classList.remove('hidden');
        setupLoading.classList.add('hidden');
    }
}

// Display current question
function displayCurrentQuestion() {
    const question = state.questions[state.currentQuestionIndex];
    const totalQuestions = state.questions.length;
    const currentNum = state.currentQuestionIndex + 1;

    document.getElementById('currentQuestion').textContent = question.question;
    document.getElementById('progressText').textContent = `Question ${currentNum} of ${totalQuestions}`;
    document.getElementById('progressBar').style.width = `${(currentNum / totalQuestions) * 100}%`;

    // Reset UI
    document.getElementById('recordingControls').classList.remove('hidden');
    document.getElementById('submitBtn').classList.add('hidden');
    document.getElementById('evaluationResult').classList.add('hidden');
    document.getElementById('evaluationLoading').classList.add('hidden');
    document.getElementById('recordBtn').disabled = false;
    document.getElementById('liveTranscriptContainer').classList.add('hidden');
    interviewError.classList.add('hidden');
    
    // Reset live transcript
    state.liveTranscript = '';
}

// Toggle audio recording
async function toggleRecording() {
    if (!state.isRecording) {
        await startRecording();
    } else {
        stopRecording();
    }
}

// Start recording
async function startRecording() {
    try {
        const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
        state.mediaRecorder = new MediaRecorder(stream);
        state.audioChunks = [];

        state.mediaRecorder.ondataavailable = (event) => {
            state.audioChunks.push(event.data);
        };

        state.mediaRecorder.onstop = () => {
            const audioBlob = new Blob(state.audioChunks, { type: 'audio/wav' });
            state.currentAudioBlob = audioBlob;
            
            // Show submit button
            document.getElementById('recordingControls').classList.add('hidden');
            document.getElementById('liveTranscriptContainer').classList.add('hidden');
            document.getElementById('submitBtn').classList.remove('hidden');
        };

        state.mediaRecorder.start();
        state.isRecording = true;

        // Start speech recognition for live transcript
        state.liveTranscript = '';
        if (state.recognition) {
            try {
                state.recognition.start();
                document.getElementById('liveTranscriptContainer').classList.remove('hidden');
                document.getElementById('liveTranscript').innerHTML = '<span class="text-gray-400 italic">Listening...</span>';
            } catch (error) {
                console.warn('Could not start speech recognition:', error);
            }
        }

        // Update UI
        const recordBtn = document.getElementById('recordBtn');
        recordBtn.classList.remove('bg-red-600', 'hover:bg-red-700');
        recordBtn.classList.add('bg-gray-600', 'hover:bg-gray-700');
        document.getElementById('recordBtnText').textContent = 'Stop Recording';
        document.getElementById('recordingStatus').textContent = 'Recording... Click to stop';

    } catch (error) {
        console.error('Error accessing microphone:', error);
        interviewError.textContent = 'Error: Could not access microphone. Please grant microphone permissions.';
        interviewError.classList.remove('hidden');
    }
}

// Stop recording
function stopRecording() {
    if (state.mediaRecorder && state.isRecording) {
        state.mediaRecorder.stop();
        state.isRecording = false;

        // Stop speech recognition
        if (state.recognition) {
            try {
                state.recognition.stop();
            } catch (error) {
                console.warn('Error stopping speech recognition:', error);
            }
        }

        // Stop all tracks
        state.mediaRecorder.stream.getTracks().forEach(track => track.stop());

        // Reset button UI
        const recordBtn = document.getElementById('recordBtn');
        recordBtn.classList.remove('bg-gray-600', 'hover:bg-gray-700');
        recordBtn.classList.add('bg-red-600', 'hover:bg-red-700');
        document.getElementById('recordBtnText').textContent = 'Start Recording';
        document.getElementById('recordingStatus').textContent = 'Click to start recording your answer';
    }
}

// Submit answer for evaluation
async function handleSubmitAnswer() {
    if (!state.currentAudioBlob) {
        interviewError.textContent = 'No audio recorded. Please record your answer first.';
        interviewError.classList.remove('hidden');
        return;
    }

    // Show loading state
    document.getElementById('submitBtn').classList.add('hidden');
    document.getElementById('evaluationLoading').classList.remove('hidden');
    interviewError.classList.add('hidden');

    try {
        const question = state.questions[state.currentQuestionIndex];
        const formData = new FormData();
        formData.append('audio', state.currentAudioBlob, 'answer.wav');

        const response = await fetch(
            `${API_BASE_URL}/evaluate-answer?session_id=${state.sessionId}&question_id=${question.id}`,
            {
                method: 'POST',
                body: formData
            }
        );

        if (!response.ok) {
            throw new Error('Failed to evaluate answer');
        }

        const evaluation = await response.json();
        state.answers.push(evaluation);

        // Display evaluation result
        displayEvaluation(evaluation);

    } catch (error) {
        console.error('Error:', error);
        interviewError.textContent = `Error: ${error.message}. Please try again.`;
        interviewError.classList.remove('hidden');
        document.getElementById('submitBtn').classList.remove('hidden');
        document.getElementById('evaluationLoading').classList.add('hidden');
    }
}

// Display evaluation result
function displayEvaluation(evaluation) {
    document.getElementById('evaluationLoading').classList.add('hidden');
    document.getElementById('evaluationResult').classList.remove('hidden');

    // Transcript
    document.getElementById('transcript').textContent = evaluation.transcript;

    // Score
    const score = Math.round(evaluation.score_data.final_score);
    document.getElementById('finalScore').textContent = score;
    document.getElementById('grade').textContent = evaluation.score_data.grade;

    // NLP Metrics
    const metrics = evaluation.nlp_metrics;
    document.getElementById('semanticScore').textContent = `${Math.round(metrics.semantic_similarity * 100)}%`;
    document.getElementById('keywordScore').textContent = `${Math.round(metrics.keyword_coverage * 100)}%`;
    document.getElementById('commScore').textContent = `${Math.round(metrics.communication_quality * 100)}%`;

    // Feedback
    document.getElementById('feedback').textContent = evaluation.feedback;

    // Update next button text
    const isLastQuestion = state.currentQuestionIndex === state.questions.length - 1;
    document.getElementById('nextBtn').textContent = isLastQuestion ? 'View Final Report' : 'Next Question';
}

// Handle next question
async function handleNextQuestion() {
    state.currentQuestionIndex++;

    if (state.currentQuestionIndex < state.questions.length) {
        // Show next question
        displayCurrentQuestion();
        state.currentAudioBlob = null;
    } else {
        // Show final report
        await loadFinalReport();
    }
}

// Load and display final report
async function loadFinalReport() {
    try {
        const response = await fetch(`${API_BASE_URL}/final-report/${state.sessionId}`);
        
        if (!response.ok) {
            throw new Error('Failed to load final report');
        }

        const report = await response.json();
        displayFinalReport(report);

        // Switch to report screen
        interviewScreen.classList.add('hidden');
        reportScreen.classList.remove('hidden');

    } catch (error) {
        console.error('Error:', error);
        interviewError.textContent = `Error loading report: ${error.message}`;
        interviewError.classList.remove('hidden');
    }
}

// Display final report
function displayFinalReport(report) {
    // Overall performance
    const avgScore = Math.round(report.overall_performance.average_score);
    document.getElementById('avgScore').textContent = avgScore;
    document.getElementById('overallGrade').textContent = report.overall_performance.grade;
    document.getElementById('recommendation').textContent = report.overall_performance.recommendation;

    // Strengths
    const strengthsList = document.getElementById('strengthsList');
    strengthsList.innerHTML = '';
    report.strengths.forEach(strength => {
        const li = document.createElement('li');
        li.textContent = strength;
        strengthsList.appendChild(li);
    });

    // Areas for improvement
    const improvementsList = document.getElementById('improvementsList');
    improvementsList.innerHTML = '';
    report.areas_for_improvement.forEach(area => {
        const li = document.createElement('li');
        li.textContent = area;
        improvementsList.appendChild(li);
    });

    // Question breakdown
    const breakdown = document.getElementById('questionBreakdown');
    breakdown.innerHTML = '';
    report.question_details.forEach((detail, index) => {
        const div = document.createElement('div');
        div.className = 'bg-gray-50 p-4 rounded-md';
        div.innerHTML = `
            <div class="flex justify-between items-center mb-2">
                <span class="font-medium text-gray-800">Question ${index + 1}</span>
                <span class="text-lg font-bold text-blue-600">${Math.round(detail.score)}/100</span>
            </div>
            <p class="text-sm text-gray-600">${detail.question}</p>
        `;
        breakdown.appendChild(div);
    });
}

// Restart interview
function restartInterview() {
    // Reset state
    state = {
        sessionId: null,
        questions: [],
        currentQuestionIndex: 0,
        answers: [],
        mediaRecorder: null,
        audioChunks: [],
        isRecording: false,
        recognition: state.recognition, // Keep recognition instance
        liveTranscript: ''
    };

    // Reset UI
    reportScreen.classList.add('hidden');
    setupScreen.classList.remove('hidden');
    setupForm.classList.remove('hidden');
    setupLoading.classList.add('hidden');
    setupError.classList.add('hidden');
    setupForm.reset();
}
