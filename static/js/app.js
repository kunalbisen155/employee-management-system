document.addEventListener("DOMContentLoaded", function () {
    document.querySelectorAll(".alert").forEach(function (alert) {
        setTimeout(function () {
            const bsAlert = bootstrap.Alert.getOrCreateInstance(alert);
            bsAlert.close();
        }, 4500);
    });

    const phoneInputs = document.querySelectorAll('input[type="tel"]');
    phoneInputs.forEach(function (input) {
        input.addEventListener("input", function () {
            const val = this.value.replace(/[^\d\s\-\(\)\+]/g, "");
            this.value = val;
        });
    });

    const salaryInput = document.querySelector('input[name="salary"]');
    if (salaryInput) {
        salaryInput.addEventListener("blur", function () {
            const val = parseFloat(this.value);
            if (!isNaN(val) && val < 0) {
                this.value = 0;
                this.classList.add("is-invalid");
            } else {
                this.classList.remove("is-invalid");
            }
        });
    }

    const forms = document.querySelectorAll("form[novalidate]");
    forms.forEach(function (form) {
        form.addEventListener("submit", function (event) {
            if (!form.checkValidity()) {
                event.preventDefault();
                event.stopPropagation();
            }
            form.classList.add("was-validated");
        });
    });

    const btnAiInsights = document.getElementById("btnAiInsights");
    const aiInsightsResult = document.getElementById("aiInsightsResult");
    const aiInsightsMeta = document.getElementById("aiInsightsMeta");
    if (btnAiInsights && aiInsightsResult) {
        btnAiInsights.addEventListener("click", async function () {
            btnAiInsights.disabled = true;
            aiInsightsResult.textContent = "Analyzing workforce data…";
            aiInsightsMeta.textContent = "";
            try {
                const res = await fetch("/ai/workforce-insights", { method: "POST" });
                const data = await res.json();
                if (!res.ok) throw new Error(data.error || "Request failed");
                aiInsightsResult.textContent = data.insights;
                aiInsightsMeta.textContent = data.source === "openai"
                    ? "Powered by OpenAI"
                    : "Local insights (add OPENAI_API_KEY for full AI)";
            } catch (e) {
                aiInsightsResult.textContent = "Could not load insights. Please try again.";
            } finally {
                btnAiInsights.disabled = false;
            }
        });
    }

    const btnAiPosition = document.getElementById("btnAiPosition");
    const positionInput = document.getElementById("positionInput");
    const aiPositionHint = document.getElementById("aiPositionHint");
    if (btnAiPosition && positionInput && aiPositionHint) {
        btnAiPosition.addEventListener("click", async function () {
            const deptSelect = document.querySelector('select[name="department_id"]');
            const deptName = deptSelect && deptSelect.selectedOptions[0]
                ? deptSelect.selectedOptions[0].text.replace(/^—.*—$/, "").trim()
                : "";
            btnAiPosition.disabled = true;
            aiPositionHint.textContent = "Generating suggestion…";
            try {
                const res = await fetch("/ai/suggest-position", {
                    method: "POST",
                    headers: { "Content-Type": "application/json" },
                    body: JSON.stringify({
                        position: positionInput.value,
                        department: deptName.startsWith("—") ? "" : deptName,
                    }),
                });
                const data = await res.json();
                if (!res.ok) throw new Error(data.error || "Request failed");
                aiPositionHint.textContent = data.suggestion;
            } catch (e) {
                aiPositionHint.textContent = "Could not generate hint.";
            } finally {
                btnAiPosition.disabled = false;
            }
        });
    }
});
