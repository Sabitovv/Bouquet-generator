const form = document.getElementById("bouquetForm");
const submitBtn = document.getElementById("submitBtn");
const cards = document.getElementById("cards");
const statusText = document.getElementById("statusText");
const cardTemplate = document.getElementById("cardTemplate");

let latestRequest = null;

function csvToArray(value) {
  if (!value || !value.trim()) return [];
  return value
    .split(",")
    .map((s) => s.trim())
    .filter(Boolean);
}

function setStatus(text) {
  statusText.textContent = text;
}

function renderList(ul, lines, formatter) {
  ul.innerHTML = "";
  lines.forEach((line) => {
    const li = document.createElement("li");
    li.textContent = formatter(line);
    ul.appendChild(li);
  });
}

function optionTitle(optionType) {
  const map = {
    "budget-safe": "Budget Safe",
    balanced: "Balanced",
    "premium-within-budget": "Premium Within Budget",
  };
  return map[optionType] || optionType;
}

async function explainOption(option, explanationEl, button) {
  button.disabled = true;
  button.textContent = "Generating...";
  explanationEl.textContent = "";
  try {
    const resp = await fetch("/explain-bouquet", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ request: latestRequest, option }),
    });
    if (!resp.ok) {
      explanationEl.textContent = "Could not generate explanation.";
      return;
    }
    const data = await resp.json();
    explanationEl.textContent = data.explanation;
  } catch {
    explanationEl.textContent = "Could not generate explanation.";
  } finally {
    button.disabled = false;
    button.textContent = "Explain Option";
  }
}

async function previewOption(option, imageEl, fallbackEl, button) {
  button.disabled = true;
  button.textContent = "Rendering...";
  imageEl.hidden = true;
  fallbackEl.hidden = true;
  fallbackEl.textContent = "";

  try {
    const resp = await fetch("/generate-preview", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ request: latestRequest, option }),
    });

    if (!resp.ok) {
      fallbackEl.hidden = false;
      fallbackEl.textContent = "Preview generation failed.";
      return;
    }

    const data = await resp.json();
    if (data.status === "generated" && data.image_url) {
      imageEl.src = data.image_url;
      imageEl.hidden = false;
      return;
    }

    fallbackEl.hidden = false;
    fallbackEl.textContent = `Image unavailable. Prompt used: ${data.prompt_used}`;
  } catch {
    fallbackEl.hidden = false;
    fallbackEl.textContent = "Preview generation failed.";
  } finally {
    button.disabled = false;
    button.textContent = "Generate Preview";
  }
}

function renderOptions(options) {
  cards.innerHTML = "";
  options.forEach((option) => {
    const node = cardTemplate.content.firstElementChild.cloneNode(true);
    node.querySelector(".option-name").textContent = option.bouquet_name;
    node.querySelector(".pill").textContent = optionTitle(option.option_type);
    node.querySelector(".reason").textContent = option.reason;
    node.querySelector(".price").textContent = `Total: $${option.total_price.toFixed(2)} / Budget: $${option.target_budget.toFixed(2)}`;
    node.querySelector(".colors").textContent = `Colors: ${option.used_colors.join(", ") || "mixed"}`;

    const flowerUl = node.querySelector(".flower-lines");
    renderList(flowerUl, option.items, (l) => `${l.qty} x ${l.flower_name} ($${l.line_total.toFixed(2)})`);

    const materialUl = node.querySelector(".material-lines");
    renderList(materialUl, option.materials, (m) => `${m.qty} x ${m.material_name} ($${m.line_total.toFixed(2)})`);

    const explanationEl = node.querySelector(".explanation");
    const explainBtn = node.querySelector(".explain-btn");
    explainBtn.addEventListener("click", () => explainOption(option, explanationEl, explainBtn));

    const imageEl = node.querySelector(".preview-image");
    const previewFallbackEl = node.querySelector(".preview-fallback");
    const previewBtn = node.querySelector(".preview-btn");
    previewBtn.addEventListener("click", () => previewOption(option, imageEl, previewFallbackEl, previewBtn));

    if (!option.constraint_check.passed) {
      explanationEl.textContent = `Constraint errors: ${option.constraint_check.errors.join("; ")}`;
    }

    cards.appendChild(node);
  });
}

form.addEventListener("submit", async (event) => {
  event.preventDefault();

  const payload = {
    prompt: document.getElementById("prompt").value.trim(),
    budget: Number(document.getElementById("budget").value),
    occasion: document.getElementById("occasion").value.trim() || null,
    style: document.getElementById("style").value.trim() || null,
    size: document.getElementById("size").value,
    preferred_colors: csvToArray(document.getElementById("colors").value),
    must_have: csvToArray(document.getElementById("mustHave").value),
    exclude: csvToArray(document.getElementById("exclude").value),
  };

  submitBtn.disabled = true;
  submitBtn.textContent = "Generating...";
  setStatus("Building bouquet options...");
  cards.innerHTML = "";

  try {
    const response = await fetch("/recommend-bouquet", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });

    if (!response.ok) {
      setStatus("Request failed. Check API logs.");
      return;
    }

    const data = await response.json();
    latestRequest = data.request;
    renderOptions(data.options || []);
    setStatus(`Generated ${data.options.length} bouquet options.`);
  } catch {
    setStatus("Request failed. Check API logs.");
  } finally {
    submitBtn.disabled = false;
    submitBtn.textContent = "Generate Bouquet Options";
  }
});
