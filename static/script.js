document.addEventListener("DOMContentLoaded", function () {

    const form = document.getElementById("analyzeForm");

    form.addEventListener("submit", function (e) {
        e.preventDefault();

        const formData = new FormData(form);

        fetch("/analyze", {
            method: "POST",
            body: formData
        })
        .then(res => res.json())
        .then(data => render(data));
    });
});


function render(data){

    const container = document.getElementById("results");
    container.innerHTML = "";

    // ================= STUDENT MODE =================
    if(data.mode === "student"){

        let labels = [];
        let scores = [];

        container.innerHTML += `
            <div class="card">
                <h2>Resume Strength: ${data.resume_score}%</h2>
            </div>
        `;

        data.results.forEach((r,i)=>{

            labels.push(r.career);
            scores.push(r.confidence);

            container.innerHTML += `
                <div class="card ${i===0?'top-recommendation':''}">
                    <h2>${r.career}</h2>
                    <p>Confidence: ${r.confidence}%</p>
                    <p>Coverage: ${r.coverage}%</p>
                    <p>Missing: ${r.missing.length ? r.missing.join(", ") : "None 🎉"}</p>
                    <p>${r.explanation}</p>
                </div>
            `;
        });

        // ===== ADD CHART BACK =====
        container.innerHTML += `
            <div class="card">
                <h2>Career Confidence Comparison</h2>
                <canvas id="chart"></canvas>
            </div>
        `;

        renderChart(labels, scores);
    }

    // ================= INSTITUTION MODE =================
    if(data.mode === "institution"){

        container.innerHTML += `
            <div class="card">
                <h2>Curriculum Industry Relevance: ${data.industry_relevance_score}%</h2>
            </div>

            <div class="card">
                <h3>Missing Industry Skills</h3>
                <p>${data.missing_skills.slice(0,10).join(", ")}</p>
            </div>

            <div class="card">
                <h3>Recommendations</h3>
                <ul>
                    ${data.recommendations.map(r=>`<li>${r}</li>`).join("")}
                </ul>
            </div>
        `;
    }
}


function renderChart(labels, scores){

    const canvas = document.getElementById("chart");
    if(!canvas || typeof Chart === "undefined") return;

    const ctx = canvas.getContext("2d");

    new Chart(ctx, {
        type: "bar",
        data: {
            labels: labels,
            datasets: [{
                label: "Confidence %",
                data: scores,
                borderRadius: 12
            }]
        },
        options: {
            responsive: true,
            scales: {
                y: {
                    beginAtZero: true,
                    max: 100
                }
            }
        }
    });
}