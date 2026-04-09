const form = document.querySelector("#resume-form");
const summaryOutput = document.querySelector("#summary-output");
const keywordOutput = document.querySelector("#keyword-output");
const experienceOutput = document.querySelector("#experience-output");
const suggestionsOutput = document.querySelector("#suggestions-output");
const markdownOutput = document.querySelector("#markdown-output");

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
  markdownOutput.value = "";

  try {
    const response = await fetch("/api/optimize", {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify(payload),
    });

    if (!response.ok) {
      throw new Error("生成失败");
    }

    const result = await response.json();
    summaryOutput.textContent = result.summary || "暂无结果";
    renderKeywords(result.keywords || []);
    renderList(experienceOutput, [...(result.experience || []), ...(result.projects || [])]);
    renderList(suggestionsOutput, result.suggestions || []);
    markdownOutput.value = result.markdown || "";
  } catch (error) {
    summaryOutput.textContent = "请求失败，请检查服务是否启动。";
  }
});
