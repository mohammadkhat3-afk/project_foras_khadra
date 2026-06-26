const textArea = document.querySelector("#opportunityText");
const analyzeBtn = document.querySelector("#analyzeBtn");
const languageSelect = document.querySelector("#languageSelect");
const exampleButtons = document.querySelector("#exampleButtons");
const healthBadge = document.querySelector("#healthBadge");
const emptyState = document.querySelector("#emptyState");
const loadingState = document.querySelector("#loadingState");
const resultContent = document.querySelector("#resultContent");
const resultTemplate = document.querySelector("#resultTemplate");
const copyBtn = document.querySelector("#copyBtn");

let lastResult = null;

async function fetchHealth() {
  try {
    const response = await fetch("/api/health");
    const data = await response.json();
    healthBadge.classList.add("ok");
    healthBadge.textContent = data.ai_configured ? "AI مفعّل" : "وضع تجريبي بدون مفتاح API";
  } catch {
    healthBadge.textContent = "تعذر فحص الاتصال";
  }
}

async function loadExamples() {
  const response = await fetch("/api/examples");
  const data = await response.json();
  exampleButtons.innerHTML = "";
  data.examples.forEach((example) => {
    const btn = document.createElement("button");
    btn.type = "button";
    btn.textContent = example.title;
    btn.addEventListener("click", () => {
      textArea.value = example.text;
      textArea.focus();
    });
    exampleButtons.appendChild(btn);
  });
}

function fillText(root, field, value) {
  const element = root.querySelector(`[data-field="${field}"]`);
  if (element) element.textContent = value || "-";
}

function fillList(root, field, items) {
  const element = root.querySelector(`[data-field="${field}"]`);
  element.innerHTML = "";
  (items || []).forEach((item) => {
    const li = document.createElement("li");
    li.textContent = item;
    element.appendChild(li);
  });
}

function renderResult(result) {
  lastResult = result;
  const node = resultTemplate.content.cloneNode(true);
  fillText(node, "opportunity_type", result.opportunity_type);
  fillText(node, "confidence", `${Math.round(result.confidence * 100)}%`);
  fillText(node, "summary", result.summary);
  fillText(node, "target_audience", result.target_audience);
  fillText(node, "country_or_region", result.country_or_region);
  fillText(node, "deadline", result.deadline);
  fillText(node, "green_relevance", result.green_relevance);
  fillText(node, "ai_provider", result.ai_provider);
  fillList(node, "eligibility", result.eligibility);
  fillList(node, "benefits", result.benefits);
  fillList(node, "required_actions", result.required_actions);

  const tags = node.querySelector('[data-field="tags"]');
  tags.innerHTML = "";
  (result.tags || []).forEach((tag) => {
    const span = document.createElement("span");
    span.className = "tag";
    span.textContent = tag;
    tags.appendChild(span);
  });

  resultContent.innerHTML = "";
  resultContent.appendChild(node);
  emptyState.classList.add("hidden");
  loadingState.classList.add("hidden");
  resultContent.classList.remove("hidden");
  copyBtn.disabled = false;
}

async function analyze() {
  const text = textArea.value.trim();
  if (text.length < 60) {
    alert("يرجى إدخال وصف أطول للفرصة حتى يكون التحليل مفيدًا.");
    return;
  }
  analyzeBtn.disabled = true;
  copyBtn.disabled = true;
  emptyState.classList.add("hidden");
  resultContent.classList.add("hidden");
  loadingState.classList.remove("hidden");

  try {
    const response = await fetch("/api/analyze", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ text, language: languageSelect.value }),
    });
    if (!response.ok) {
      const error = await response.json();
      throw new Error(error.detail || "Request failed");
    }
    const result = await response.json();
    renderResult(result);
  } catch (error) {
    loadingState.classList.add("hidden");
    emptyState.classList.remove("hidden");
    alert(`حدث خطأ أثناء التحليل: ${error.message}`);
  } finally {
    analyzeBtn.disabled = false;
  }
}

copyBtn.addEventListener("click", async () => {
  if (!lastResult) return;
  await navigator.clipboard.writeText(JSON.stringify(lastResult, null, 2));
  copyBtn.textContent = "تم النسخ";
  setTimeout(() => (copyBtn.textContent = "نسخ JSON"), 1200);
});

analyzeBtn.addEventListener("click", analyze);

fetchHealth();
loadExamples();
