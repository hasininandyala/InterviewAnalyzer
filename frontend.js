
// ===========================
// 1. CONFIGURATION
// ===========================

const BACKEND_URL = "http://127.0.0.1:5001";

const LEVELS = {
  easy: { count: 3, seconds: 120 },
  medium: { count: 4, seconds: 90 },
  hard: { count: 5, seconds: 60 }
};

// ===========================
// 2. STATE
// ===========================

let state = {
  level: "medium",
  count: 4,
  seconds: 90,
  index: 0,
  questions: [],
  answers: [],
  timeLeft: 90,
  timerId: null,
  video: null,
  submitting: false
};

let recorder = null;
let stream = null;
let videoChunks = [];

// ===========================
// 3. NAVIGATION
// ===========================

function show(id) {
  document.querySelectorAll(".page").forEach(page => {
    page.classList.toggle("active", page.id === id);
  });

  document.querySelectorAll(".tab").forEach(tab => {
    tab.classList.toggle(
      "active",
      tab.dataset.page === id
    );
  });

  if (id !== "interview") {
    stopTimer();
  }

  window.scrollTo(0, 0);
}

function go(id) {
  if (state.submitting) return;

  if (
    document.getElementById("interview").classList.contains("active")
  ) {
    const hasProgress =
      state.answers.length > 0 ||
      document.getElementById("textAns").value.trim() !== "" ||
      state.video !== null ||
      (recorder && recorder.state === "recording");

    if (
      hasProgress &&
      !confirm("Leave the interview? Your current progress will be lost.")
    ) {
      return;
    }

    stopTimer();
    stopCamera();
    resetVideo();
  }

  show(id);
}

function leaveInterview() {
  go("setup");
}

// ===========================
// 4. INTERVIEW SETTINGS
// ===========================

function formatTime(seconds) {
  const minutes = Math.floor(seconds / 60);
  const secs = String(seconds % 60).padStart(2, "0");

  return `${minutes}:${secs}`;
}

function selectLevel(level) {
  state.level = level;
  state.count = LEVELS[level].count;
  state.seconds = LEVELS[level].seconds;

  document.getElementById("countRange").value = state.count;
  document.getElementById("timeRange").value = state.seconds;

  updateSettings(false);
}

function updateSettings(clearPreset = true) {
  state.count = Number(
    document.getElementById("countRange").value
  );

  state.seconds = Number(
    document.getElementById("timeRange").value
  );

  if (clearPreset) {
    state.level = "custom";
  }

  document.getElementById("countVal").textContent =
    state.count;

  document.getElementById("timeVal").textContent =
    formatTime(state.seconds);

  document.getElementById("summaryBox").textContent =
    `${state.count} questions · ${formatTime(state.seconds)} per question`;

  document.querySelectorAll(".option").forEach(option => {
    option.classList.toggle(
      "selected",
      option.id === state.level
    );
  });
}

// ===========================
// 5. START INTERVIEW
// ===========================

function startInterview() {
  stopTimer();
  resetVideo();

  state.index = 0;
  state.answers = [];

  state.questions = Array.from(
    { length: state.count },
    () => ({ text: "" })
  );

  show("interview");
  loadQuestion();
}

function loadQuestion() {
  const question = state.questions[state.index];

  document.getElementById("progText").textContent =
    `Question ${state.index + 1} of ${state.questions.length}`;

  document.getElementById("progBar").style.width =
    `${(state.index / state.questions.length) * 100}%`;

  document.getElementById("ownQ").value = question.text;
  document.getElementById("textAns").value = "";

  document.getElementById("submitStatus").textContent = "";

  document.getElementById("submitStatus").className = "note";

  document.querySelectorAll(".star").forEach(box => {
    box.checked = false;
  });

  document.getElementById("nextBtn").textContent =
    state.index === state.questions.length - 1
      ? "Submit & See Feedback"
      : "Submit & Continue";

  document.getElementById("nextBtn").disabled = false;

  resetVideo();
  renderQuestion();
  startTimer();
}

function renderQuestion() {
  const question = state.questions[state.index].text;

  document.getElementById("qText").textContent =
    question || "Enter your own interview question below.";
}

function setOwnQ() {
  state.questions[state.index].text =
    document.getElementById("ownQ").value.trim();

  renderQuestion();
}

// ===========================
// 6. TIMER
// ===========================

function startTimer() {
  stopTimer();

  state.timeLeft = state.seconds;
  drawTimer();

  state.timerId = setInterval(() => {
    if (state.submitting) return;

    state.timeLeft--;
    drawTimer();

    if (state.timeLeft <= 0) {
      stopTimer();
      submitAnswer(true);
    }
  }, 1000);
}

function stopTimer() {
  if (state.timerId !== null) {
    clearInterval(state.timerId);
    state.timerId = null;
  }
}

function drawTimer() {
  const timer = document.getElementById("timer");

  timer.textContent = formatTime(
    Math.max(0, state.timeLeft)
  );

  timer.classList.toggle(
    "low",
    state.timeLeft <= 10
  );
}

// ===========================
// 7. VIDEO RECORDING
// ===========================

async function toggleRecord() {
  const button = document.getElementById("recBtn");
  const status = document.getElementById("recStatus");
  const video = document.getElementById("vid");

  if (recorder && recorder.state === "recording") {
    recorder.stop();
    return;
  }

  try {
    stream = await navigator.mediaDevices.getUserMedia({
      video: true,
      audio: true
    });

    video.srcObject = stream;
    video.style.display = "block";
    video.muted = true;
    video.controls = false;

    await video.play();

    videoChunks = [];
    recorder = new MediaRecorder(stream);

    recorder.ondataavailable = event => {
      if (event.data.size > 0) {
        videoChunks.push(event.data);
      }
    };

    recorder.onstop = () => {
      const blob = new Blob(videoChunks, {
        type: recorder.mimeType || "video/webm"
      });

      if (stream) {
        stream.getTracks().forEach(track => track.stop());
        stream = null;
      }

      state.video = blob;

      video.srcObject = null;
      video.src = URL.createObjectURL(blob);
      video.controls = true;
      video.muted = false;

      button.textContent = "🔴 Record Again";
      status.textContent = "Recording saved locally.";
    };

    recorder.start();

    button.textContent = "⏹ Stop Recording";
    status.textContent = "Recording...";

  } catch (error) {
    status.textContent =
      "Could not access the camera. You can type your answer instead.";

    console.error(error);
  }
}

function stopCamera() {
  if (recorder && recorder.state === "recording") {
    return new Promise(resolve => {
      recorder.addEventListener("stop", () => {
        if (stream) {
          stream.getTracks().forEach(track => track.stop());
          stream = null;
        }

        resolve();
      }, { once: true });

      recorder.stop();
    });
  }

  if (stream) {
    stream.getTracks().forEach(track => track.stop());
    stream = null;
  }

  return Promise.resolve();
}

function loadFile(event) {
  const file = event.target.files[0];

  if (!file) return;

  stopCamera();

  state.video = file;

  const video = document.getElementById("vid");

  video.srcObject = null;
  video.src = URL.createObjectURL(file);
  video.style.display = "block";
  video.controls = true;

  document.getElementById("recStatus").textContent =
    `Uploaded: ${file.name}`;
}

function resetVideo() {
  stopCamera();

  state.video = null;

  const video = document.getElementById("vid");

  video.pause();
  video.srcObject = null;
  video.removeAttribute("src");
  video.load();
  video.style.display = "none";

  document.getElementById("videoFile").value = "";

  document.getElementById("recBtn").textContent =
    "🔴 Start Recording";

  document.getElementById("recStatus").textContent =
    "You do not need to record for text-answer testing.";
}

// ===========================
// 8. CONNECT TO FLASK
// ===========================

async function evaluateAnswer(question, answer) {
  const response = await fetch(
    `${BACKEND_URL}/evaluate`,
    {
      method: "POST",
      headers: {
        "Content-Type": "application/json"
      },
      body: JSON.stringify({
        question: question,
        answer: answer
      })
    }
  );

  const data = await response.json();

  if (!response.ok) {
    throw new Error(
      data.error || "Backend evaluation failed"
    );
  }

  return data;
}
async function evaluateRecording(question, recording) {
  const formData = new FormData();

  formData.append("question", question);
  formData.append("recording", recording, "interview.webm");

  const response = await fetch(
    `${BACKEND_URL}/evaluate-recording`,
    {
      method: "POST",
      body: formData
    }
  );

  const data = await response.json();

  if (!response.ok) {
    throw new Error(
      data.error || "Recording evaluation failed"
    );
  }

  return data;
}
// ===========================
// 9. SUBMIT ANSWER
// ===========================


async function submitAnswer(auto = false) {
  if (state.submitting) return;

  const question =
    state.questions[state.index].text.trim();

  const answer =
    document.getElementById("textAns").value.trim();

  const status =
    document.getElementById("submitStatus");

  const button =
    document.getElementById("nextBtn");

  const recordingInProgress =
    recorder && recorder.state === "recording";

  const hasVideo =
    Boolean(state.video || recordingInProgress);

  if (!question) {
    status.textContent =
      "Please enter a practice question first.";

    status.className = "error";
    return;
  }

  if (!auto && !answer && !hasVideo) {
    status.textContent =
      "Please type an answer or record/upload a video.";

    status.className = "error";
    return;
  }

  state.submitting = true;
  stopTimer();

  button.disabled = true;
  button.textContent = "Submitting...";

  let feedback = null;
  let backendError = null;

  try {
    // Finish saving an active recording before submitting it.
    if (recordingInProgress) {
      status.textContent = "Finishing recording...";

      await new Promise(resolve => {
        recorder.addEventListener(
          "stop",
          resolve,
          { once: true }
        );

        recorder.stop();
      });
    }

    status.className = "note";
    status.textContent = "Processing your answer...";

    // Submit a recording or uploaded video.
    if (state.video) {
      feedback = await evaluateRecording(
        question,
        state.video
      );

      console.log("Recording feedback:", feedback);

      status.textContent =
        "Recording successfully transcribed and evaluated.";

      status.className = "success";

    // Otherwise, submit the typed answer.
    } else if (answer) {
      feedback = await evaluateAnswer(
        question,
        answer
      );

      console.log("Flask feedback:", feedback);

      status.textContent =
        "Answer successfully evaluated by the Flask backend.";

      status.className = "success";
    }

  } catch (error) {
    console.error("Submission error:", error);

    backendError = error.message;

    status.textContent =
      "Could not process your answer. Check the Flask server.";

    status.className = "error";

  } finally {
    state.answers.push({
      question: question,
      text: answer,
      transcript: feedback?.transcript || "",
      hasVideo: hasVideo,
      timedOut: Boolean(auto),
      star: document.querySelectorAll(".star:checked").length,
      feedback: feedback,
      backendError: backendError
    });

    state.index++;
    state.submitting = false;

    if (state.index < state.questions.length) {
      loadQuestion();
    } else {
      showFeedback();
    }
  }
}

// ===========================
// 10. DISPLAY FEEDBACK
// ===========================

function showFeedback() {
  stopTimer();
  show("feedback");

  const answered = state.answers.filter(
    item => item.text || item.hasVideo
  ).length;

  const successful = state.answers.filter(
    item => item.feedback !== null
  ).length;

  document.getElementById("sessionSummary").textContent =
    `You answered ${answered} of ${state.answers.length} questions. ` +
    `${successful} answers received a successful AI evaluation.`;

  const results = document.getElementById("backendResults");

  results.innerHTML = "";

  state.answers.forEach((item, index) => {
    const card = document.createElement("div");
    card.className = "card";

    const title = document.createElement("h3");
    title.textContent = `Question ${index + 1}`;
    card.appendChild(title);

    const question = document.createElement("p");
    question.textContent = item.question;
    card.appendChild(question);

    if (item.feedback && item.feedback.transcript) {
  const transcriptTitle = document.createElement("h4");
  transcriptTitle.textContent = "Transcription";
  card.appendChild(transcriptTitle);

  const transcript = document.createElement("p");
  transcript.className = "note";
  transcript.textContent = item.feedback.transcript;
  card.appendChild(transcript);

} else {
  const answer = document.createElement("p");
  answer.className = "note";
  answer.textContent =
    item.text || "No typed answer provided.";

  card.appendChild(answer);
}

    if (item.feedback) {
      const scores = document.createElement("div");
      scores.className = "star-grid";

      ["situation", "task", "action", "result"].forEach(key => {
        const score = document.createElement("div");
        score.className = "star-score";

        const number = document.createElement("b");
        number.textContent = item.feedback[key];

        const label = document.createElement("span");
        label.textContent =
          key.charAt(0).toUpperCase() + key.slice(1);

        score.appendChild(number);
        score.appendChild(label);
        scores.appendChild(score);
      });

      card.appendChild(scores);

      const feedbackText = document.createElement("p");
      feedbackText.textContent =
        item.feedback.feedback || "Evaluation completed.";

      card.appendChild(feedbackText);

      const note = document.createElement("p");
      note.className = "note";
      note.textContent =
        "Experimental evaluation generated by the local Qwen model.";

      card.appendChild(note);

    } else {
      const warning = document.createElement("p");
      warning.className = "error";

      if (item.backendError) {
        warning.textContent =
          "Flask request failed: " + item.backendError;
      } else if (item.hasVideo) {
        warning.textContent =
          "Your recording could not be evaluated. Please try again.";
      } else {
        warning.textContent =
          "No answer was available for backend evaluation.";
      }

      card.appendChild(warning);
    }

    results.appendChild(card);
  });

  const avgStar = state.answers.length
    ? state.answers.reduce(
        (total, item) => total + item.star, 0
      ) / state.answers.length
    : 0;

  document.getElementById("starSelf").textContent =
    `You checked an average of ${avgStar.toFixed(1)} ` +
    `out of 4 STAR components per question.`;
}

// ===========================
// 11. INITIALIZE
// ===========================

selectLevel("medium");
show("home");
