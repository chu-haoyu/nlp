const form = document.querySelector("#convertForm");
const input = document.querySelector("#pinyinInput");
const topK = document.querySelector("#topK");
const resultTitle = document.querySelector("#resultTitle");
const bestResult = document.querySelector("#bestResult");
const message = document.querySelector("#message");
const candidateTitle = document.querySelector("#candidateTitle");
const candidateList = document.querySelector("#candidateList");
const copyButton = document.querySelector("#copyButton");
const submitButton = form.querySelector(".primary-button");
const correctionInput = document.querySelector("#correctionInput");
const learnButton = document.querySelector("#learnButton");
const learnPanel = document.querySelector(".learn-panel");

function renderCandidates(results) {
  candidateList.innerHTML = "";
  for (const item of results) {
    const row = document.createElement("li");
    const main = document.createElement("div");
    const text = document.createElement("span");
    const score = document.createElement("span");
    const learn = document.createElement("button");
    main.className = "candidate-main";
    text.className = "candidate-text";
    score.className = "candidate-score";
    learn.className = "candidate-learn";
    learn.type = "button";
    text.textContent = item.sentence;
    score.textContent = `#${item.rank}  置信度 ${item.confidence}%`;
    learn.textContent = "学习";
    learn.dataset.sentence = item.sentence;
    main.append(text, score);
    row.append(main, learn);
    candidateList.append(row);
  }
}

function renderSyllables(syllables) {
  candidateList.innerHTML = "";
  const row = document.createElement("li");
  const main = document.createElement("div");
  const text = document.createElement("span");
  const score = document.createElement("span");
  main.className = "candidate-main";
  text.className = "candidate-text";
  score.className = "candidate-score";
  text.textContent = syllables.join(" / ");
  score.textContent = `共 ${syllables.length} 个音节`;
  main.append(text, score);
  row.append(main);
  candidateList.append(row);
}

async function convert() {
  const text = input.value.trim();
  if (!text) {
    resultTitle.textContent = "转换结果";
    bestResult.textContent = "请输入中文或拼音";
    message.textContent = "示例：自然语言处理 或 zi ran yu yan chu li";
    candidateList.innerHTML = "";
    input.focus();
    return;
  }

  submitButton.disabled = true;
  submitButton.textContent = "转换中...";

  try {
    const response = await fetch("/api/smart_convert", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ text, top_k: Number(topK.value) }),
    });
    const data = await response.json();

    if (!data.ok) {
      bestResult.textContent = "未找到结果";
      message.textContent = data.message || "请检查输入。";
      candidateList.innerHTML = "";
      return;
    }

    if (data.mode === "hanzi_to_pinyin") {
      resultTitle.textContent = "拼音结果";
      candidateTitle.textContent = "拼音音节";
      bestResult.textContent = data.pinyin;
      message.textContent = "检测到中文输入，已自动转换为拼音。";
      learnPanel.hidden = true;
      renderSyllables(data.syllables);
      return;
    }

    resultTitle.textContent = "最优转换结果";
    candidateTitle.textContent = "Top-K 候选";
    bestResult.textContent = data.results[0].sentence;
    message.textContent = "检测到拼音输入，已自动转换为汉字。";
    learnPanel.hidden = false;
    renderCandidates(data.results);
  } catch (error) {
    bestResult.textContent = "服务异常";
    message.textContent = "请确认 Flask 服务正在运行。";
    candidateList.innerHTML = "";
  } finally {
    submitButton.disabled = false;
    submitButton.innerHTML = `
      <svg viewBox="0 0 24 24" aria-hidden="true">
        <path d="M5 12h14M13 6l6 6-6 6" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
      </svg>
      转换
    `;
  }
}

async function learnCorrection(sentence) {
  const pinyin = input.value.trim();
  const corrected = (sentence || correctionInput.value).trim();
  if (!pinyin || !corrected) {
    message.textContent = "请输入拼音和正确汉字结果。";
    return;
  }

  learnButton.disabled = true;
  try {
    const response = await fetch("/api/learn", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ pinyin, sentence: corrected }),
    });
    const data = await response.json();
    message.textContent = data.message || "学习完成。";
    if (data.ok) {
      correctionInput.value = "";
      await convert();
    }
  } catch (error) {
    message.textContent = "学习失败，请确认 Flask 服务正在运行。";
  } finally {
    learnButton.disabled = false;
  }
}

form.addEventListener("submit", (event) => {
  event.preventDefault();
  convert();
});

document.querySelectorAll("[data-example]").forEach((button) => {
  button.addEventListener("click", () => {
    input.value = button.dataset.example;
    convert();
  });
});

copyButton.addEventListener("click", async () => {
  const text = bestResult.textContent.trim();
  if (!text || text === "未找到结果" || text === "请输入中文或拼音") {
    return;
  }
  await navigator.clipboard.writeText(text);
  message.textContent = "结果已复制到剪贴板。";
});

learnButton.addEventListener("click", () => {
  learnCorrection("");
});

candidateList.addEventListener("click", (event) => {
  const button = event.target.closest(".candidate-learn");
  if (!button) {
    return;
  }
  learnCorrection(button.dataset.sentence || "");
});
