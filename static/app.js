const form = document.querySelector("#resume-form");
const summaryOutput = document.querySelector("#summary-output");
const keywordOutput = document.querySelector("#keyword-output");
const experienceOutput = document.querySelector("#experience-output");
const suggestionsOutput = document.querySelector("#suggestions-output");
const markdownOutput = document.querySelector("#markdown-output");
const noticeOutput = document.querySelector("#notice-output");
const modeBadge = document.querySelector("#mode-badge");
const modelBadge = document.querySelector("#model-badge");

function renderList(container, items) {
  container.innerHTML = "";
  if (!items || items.length === 0) {
    const empty = document.createElement("li");
    empty.textContent = "暂无内容";
    container.appendChild(empty);
    return;
  }

  items.forEach((item) => {
    const li = document.createElement("li");
    li.textContent = item;
    container.appendChild(li);
  });
}

function renderKeywords(items) {
  keywordOutput.innerHTML = "";
  if (!items || items.length === 0) {
    keywordOutput.textContent = "暂无关键词";
    return;
  }

  items.forEach((item) => {
    const chip = document.createElement("span");
    chip.className = "chip";
    chip.textContent = item;
    keywordOutput.appendChild(chip);
  });
}

form.addEventListener("submit", async (event) => {
  event.preventDefault();

  const formData = new FormData(form);
  const payload = Object.fromEntries(formData.entries());

  summaryOutput.textContent = "正在生成...";
  keywordOutput.textContent = "";
  experienceOutput.innerHTML = "";
  suggestionsOutput.innerHTML = "";
  noticeOutput.innerHTML = "";
  markdownOutput.value = "";
  modeBadge.textContent = "生成中";
  modelBadge.textContent = "等待结果";

  try {
    const response = await fetch("/api/optimize", {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify(payload),
    });

    if (!response.ok) {
      const errorBody = await response.json().catch(() => ({}));
      throw new Error(errorBody.error || "生成失败");
    }

    const result = await response.json();
    summaryOutput.textContent = result.summary || "暂无结果";
    renderKeywords(result.keywords || []);
    renderList(noticeOutput, result.notices || []);
    renderList(experienceOutput, [...(result.experience || []), ...(result.projects || [])]);
    renderList(suggestionsOutput, result.suggestions || []);
    markdownOutput.value = result.markdown || "";
    modeBadge.textContent = result.mode_used === "ai" ? "AI 模式" : "规则模式";
    modelBadge.textContent = result.model || "无模型";
  } catch (error) {
    summaryOutput.textContent = error.message || "请求失败，请检查服务是否启动。";
    modeBadge.textContent = "请求失败";
    modelBadge.textContent = "无结果";
  }
});
