document.addEventListener("DOMContentLoaded", () => {
  const dropzone = document.getElementById("dropzone");
  const fileInput = document.getElementById("contract_file");
  const textarea = document.getElementById("contract_text");
  const counter = document.getElementById("char_count");
  const loadSampleBtn = document.getElementById("load_sample_btn");
  const sampleHolder = document.getElementById("sample_contract_data");

  if (textarea && counter) {
    const updateCount = () => {
      counter.textContent = `${textarea.value.length.toLocaleString()} / 60,000 chars`;
    };
    textarea.addEventListener("input", updateCount);
    updateCount();
  }

  if (loadSampleBtn && textarea && sampleHolder) {
    loadSampleBtn.addEventListener("click", () => {
      textarea.value = sampleHolder.textContent.trim();
      textarea.dispatchEvent(new Event("input"));
    });
  }

  if (dropzone && fileInput) {
    dropzone.addEventListener("click", () => fileInput.click());
    dropzone.addEventListener("dragover", (e) => {
      e.preventDefault();
      dropzone.style.borderColor = "#fff";
    });
    dropzone.addEventListener("dragleave", () => {
      dropzone.style.borderColor = "";
    });
    dropzone.addEventListener("drop", (e) => {
      e.preventDefault();
      if (e.dataTransfer.files.length) {
        fileInput.files = e.dataTransfer.files;
        document.getElementById("file_name").textContent = e.dataTransfer.files[0].name;
      }
    });
    fileInput.addEventListener("change", () => {
      if (fileInput.files.length) {
        document.getElementById("file_name").textContent = fileInput.files[0].name;
      }
    });
  }

  // Translation reading-level toggle
  document.querySelectorAll("[data-level-btn]").forEach((btn) => {
    btn.addEventListener("click", () => {
      const level = btn.dataset.levelBtn;
      document.querySelectorAll("[data-level-btn]").forEach((b) => b.classList.remove("active"));
      btn.classList.add("active");
      document.querySelectorAll(".plain-translation").forEach((el) => {
        el.textContent = level === "tldr" ? (el.dataset.tldr || el.dataset.full) : el.dataset.full;
      });
    });
  });

  // Negotiation email builder
  const emailBox = document.getElementById("negotiation_email");
  const includePlainBox = document.getElementById("include_plain_in_email");
  const copyBtn = document.getElementById("copy_email_btn");

  function rebuildEmail() {
    if (!emailBox) return;
    const selected = [...document.querySelectorAll(".clause-toggle:checked")];
    if (!selected.length) {
      emailBox.value = "Select at least one clause to draft a negotiation email.";
      return;
    }
    const addPlain = includePlainBox ? includePlainBox.checked : false;
    const lines = selected.map((el, i) => {
      let line = `${i + 1}. ${el.dataset.title}: ${el.dataset.ask.replace(/\.$/, "")}.`;
      if (addPlain && el.dataset.plain) {
        line += ` (In plain terms: ${el.dataset.plain.replace(/\.$/, "")}.)`;
      }
      return line;
    });
    emailBox.value =
      "Subject: A few questions before I sign\n\nHi,\n\nThanks for sharing the agreement. Before signing, could we review these points?\n\n" +
      lines.join("\n") +
      "\n\nBest regards,\n[Your Name]";
  }

  document.querySelectorAll(".clause-toggle").forEach((cb) => cb.addEventListener("change", rebuildEmail));
  if (includePlainBox) includePlainBox.addEventListener("change", rebuildEmail);

  if (copyBtn && emailBox) {
    copyBtn.addEventListener("click", async () => {
      await navigator.clipboard.writeText(emailBox.value);
      copyBtn.textContent = "Copied!";
      setTimeout(() => (copyBtn.textContent = "Copy Email"), 1500);
    });
  }
});
