
const $ = id => document.getElementById(id);

let current = null;
let timer;
let st;


// --------------------------------------------------
// NOTIFICATIONS
// --------------------------------------------------

function notify(msg) {
    const t = $("toast");

    t.textContent = msg;
    t.classList.add("show");

    clearTimeout(timer);

    timer = setTimeout(
        () => t.classList.remove("show"),
        2600
    );
}


// --------------------------------------------------
// API REQUEST
// --------------------------------------------------

async function request(url, opt = {}) {
    const r = await fetch(url, opt);
    const d = await r.json().catch(() => ({}));

    if (!r.ok) {
        throw Error(d.detail || "Request failed");
    }

    return d;
}


// --------------------------------------------------
// LOADING AND ERROR STATES
// --------------------------------------------------

function loading() {
    $("empty").classList.add("hidden");
    $("result").classList.add("hidden");
    $("loading").classList.remove("hidden");
}

function fail(msg) {
    $("loading").classList.add("hidden");
    $("result").classList.add("hidden");
    $("empty").classList.remove("hidden");

    $("empty").querySelector("b").textContent =
        "We couldn't analyze that.";

    $("empty").querySelector("p").textContent = msg;

    notify(msg);
}


// --------------------------------------------------
// NUTRIENT DISPLAY
// --------------------------------------------------

function displayValue(value, unit = "") {
    if (
        value === null ||
        value === undefined ||
        !Number.isFinite(Number(value))
    ) {
        return "—";
    }

    return Number(value).toFixed(1) + unit;
}


// --------------------------------------------------
// DISPLAY ANALYSIS RESULTS
// --------------------------------------------------

function render(d) {
    current = d;

    $("loading").classList.add("hidden");
    $("empty").classList.add("hidden");
    $("result").classList.remove("hidden");

    const n = d.nutrients || {};
    const v = k => Number(n[k] ?? 0);

    $("foodTitle").textContent = d.food_name;

    $("foodMeta").textContent =
        `${d.serving_grams} g serving · ${d.preparation || "Nutrition estimate"} · ${d.category || "Food"}`;

    $("badge").textContent =
        d.match_type === "ai_estimate" ||
        d.match_type === "image_analysis"
            ? "AI-ASSISTED ESTIMATE"
            : "DATABASE MATCH";

    $("badge").classList.toggle(
        "ai",
        d.match_type !== "database"
    );

    $("calories").textContent =
        n.calories == null
            ? "—"
            : Math.round(v("calories"));

    $("percent").textContent =
        n.calories == null
            ? "—"
            : Math.min(
                100,
                Math.round(v("calories") / 2000 * 100)
            ) + "%";

    $("protein").textContent =
        displayValue(n.protein, " g");

    $("carbs").textContent =
        displayValue(n.carbohydrates, " g");

    $("fat").textContent =
        displayValue(n.fat, " g");

    const max = Math.max(
        v("protein"),
        v("carbohydrates"),
        v("fat"),
        1
    );

    $("pbar").style.width =
        (v("protein") / max * 100) + "%";

    $("cbar").style.width =
        (v("carbohydrates") / max * 100) + "%";

    $("fbar").style.width =
        (v("fat") / max * 100) + "%";

    const extras = [
        ["fibre", "Fibre", "g"],
        ["sugar", "Sugar", "g"],
        ["saturated_fat", "Sat. fat", "g"],
        ["sodium", "Sodium", "mg"],
        ["calcium", "Calcium", "mg"],
        ["iron", "Iron", "mg"],
        ["potassium", "Potassium", "mg"],
        ["vitamin_c", "Vitamin C", "mg"]
    ];

    $("nutrients").innerHTML = extras.map(
        ([k, label, unit]) => `
            <div>
                <small>${label}</small>
                <b>${displayValue(n[k])}</b>
                <em>${unit}</em>
            </div>
        `
    ).join("");

    $("source").textContent =
        (d.source || "Nutrition estimate") +
        " · " +
        (d.notice || "");
}


// --------------------------------------------------
// TEXT FOOD ANALYSIS
// --------------------------------------------------

async function analyze() {
    const name = $("foodName").value.trim();
    const grams = Number($("grams").value || 100);
    const preparation = $("preparation").value;

    if (!name) {
        return notify("Enter a food name first.");
    }

    if (!(grams > 0 && grams <= 5000)) {
        return notify("Serving size must be 1–5000 g.");
    }

    loading();

    try {
        const result = await request(
            "/api/analyze/text",
            {
                method: "POST",
                headers: {
                    "Content-Type": "application/json"
                },
                body: JSON.stringify({
                    food_name: name,
                    serving_grams: grams,
                    preparation: preparation || null
                })
            }
        );

        render(result);

    } catch (e) {
        fail(e.message);
    }
}


// --------------------------------------------------
// IMAGE FOOD ANALYSIS
// --------------------------------------------------

async function analyzePhoto() {
    const f = $("photo").files[0];

    if (!f) {
        return notify("Choose a food photo first.");
    }

    if (!["image/jpeg", "image/png", "image/webp"].includes(f.type)) {
        return notify("Choose a JPG, PNG or WEBP image.");
    }

    if (f.size > 8 * 1024 * 1024) {
        return notify("Image is larger than 8 MB.");
    }

    const form = new FormData();

    form.append("file", f);
    form.append(
        "serving_grams",
        $("photoGrams").value || "0"
    );

    loading();

    try {
        const result = await request(
            "/api/analyze/image",
            {
                method: "POST",
                body: form
            }
        );

        render(result);

    } catch (e) {
        fail(e.message);
    }
}


// --------------------------------------------------
// SAFE HTML TEXT
// --------------------------------------------------

function safe(s) {
    return String(s).replace(
        /[&<>"']/g,
        c => ({
            "&": "&amp;",
            "<": "&lt;",
            ">": "&gt;",
            '"': "&quot;",
            "'": "&#39;"
        })[c]
    );
}


// --------------------------------------------------
// FOOD SEARCH SUGGESTIONS
// --------------------------------------------------

$("foodName").addEventListener("input", () => {
    clearTimeout(st);

    const q = $("foodName").value.trim();

    if (q.length < 2) {
        $("suggestions").innerHTML = "";
        return;
    }

    st = setTimeout(async () => {
        try {
            const foods = await request(
                "/api/foods?q=" + encodeURIComponent(q)
            );

            $("suggestions").innerHTML =
                foods.slice(0, 8).map(food => {
                    const preparations =
                        food.preparations || [
                            food.preparation || "standard"
                        ];

                    return `
                        <button
                            class="suggestion"
                            data-pick="${safe(food.name)}"
                            data-preparation="${safe(food.preparation || "standard")}"
                        >
                            ${safe(food.name)}
                            · ${safe(food.category)}
                            <small>${safe(preparations.join(", "))}</small>
                        </button>
                    `;
                }).join("");

        } catch {
            $("suggestions").innerHTML = "";
        }
    }, 180);
});


// --------------------------------------------------
// SELECT FOOD SUGGESTION
// --------------------------------------------------

$("suggestions").onclick = e => {
    const b = e.target.closest("[data-pick]");

    if (!b) return;

    $("foodName").value = b.dataset.pick;

    if (!$("preparation").value) {
        $("preparation").value =
            b.dataset.preparation || "standard";
    }

    $("suggestions").innerHTML = "";
};


// --------------------------------------------------
// QUICK FOOD BUTTONS
// --------------------------------------------------

document.querySelectorAll("[data-food]").forEach(b => {
    b.onclick = () => {
        $("foodName").value = b.dataset.food;
        $("suggestions").innerHTML = "";
    };
});


// --------------------------------------------------
// CLEAR FOOD SEARCH
// --------------------------------------------------

$("clear").onclick = () => {
    $("foodName").value = "";
    $("suggestions").innerHTML = "";
};


// --------------------------------------------------
// TABS
// --------------------------------------------------

document.querySelectorAll(".tab").forEach(b => {
    b.onclick = () => {
        document.querySelectorAll(".tab").forEach(x => {
            x.classList.toggle("active", x === b);
        });

        $("textTab").classList.toggle(
            "hidden",
            b.dataset.tab !== "text"
        );

        $("imageTab").classList.toggle(
            "hidden",
            b.dataset.tab !== "image"
        );
    };
});


// --------------------------------------------------
// BUTTON EVENTS
// --------------------------------------------------

$("analyze").onclick = analyze;
$("analyzePhoto").onclick = analyzePhoto;

$("foodName").onkeydown = e => {
    if (e.key === "Enter") {
        analyze();
    }
};


// --------------------------------------------------
// IMAGE PREVIEW
// --------------------------------------------------

$("photo").onchange = () => {
    const f = $("photo").files[0];

    if (!f) return;

    if (!["image/jpeg", "image/png", "image/webp"].includes(f.type)) {
        notify("Choose a JPG, PNG or WEBP image.");
        $("photo").value = "";
        return;
    }

    if (f.size > 8 * 1024 * 1024) {
        notify("Image is larger than 8 MB.");
        $("photo").value = "";
        return;
    }

    if ($("preview").dataset.objectUrl) {
        URL.revokeObjectURL($("preview").dataset.objectUrl);
    }

    const url = URL.createObjectURL(f);

    $("preview").src = url;
    $("preview").dataset.objectUrl = url;
    $("preview").classList.remove("hidden");
};


// --------------------------------------------------
// DRAG AND DROP IMAGE
// --------------------------------------------------

$("drop").ondragover = e => {
    e.preventDefault();
    $("drop").style.borderColor = "#6c9a60";
};

$("drop").ondragleave = () => {
    $("drop").style.borderColor = "";
};

$("drop").ondrop = e => {
    e.preventDefault();

    $("drop").style.borderColor = "";

    const f = e.dataTransfer.files[0];

    if (f) {
        const dt = new DataTransfer();
        dt.items.add(f);

        $("photo").files = dt.files;

        $("photo").dispatchEvent(
            new Event("change")
        );
    }
};


// --------------------------------------------------
// DAILY DASHBOARD UI
// --------------------------------------------------

function createDashboard() {
    if ($("dailyDashboard")) return;

    const dashboard = document.createElement("section");

    dashboard.id = "dailyDashboard";

    dashboard.style.cssText = `
        margin:24px 0;
        padding:22px;
        border-radius:16px;
        background:var(--card,#ffffff);
        border:1px solid var(--border,#e5e7eb);
    `;

    dashboard.innerHTML = `
        <div style="
            display:flex;
            justify-content:space-between;
            align-items:center;
            gap:12px;
            flex-wrap:wrap;
            margin-bottom:18px;
        ">
            <div>
                <h2 style="margin:0 0 5px;">Today's Nutrition</h2>
                <small id="dashboardDate">Daily summary</small>
            </div>
            <button id="dashboardRefresh" type="button">
                Refresh
            </button>
        </div>

        <div style="
            display:grid;
            grid-template-columns:repeat(auto-fit,minmax(130px,1fr));
            gap:12px;
        ">
            <div class="dashboard-card">
                <small>Calories</small>
                <h2 id="dashCalories">0</h2>
                <small>kcal consumed</small>
            </div>

            <div class="dashboard-card">
                <small>Protein</small>
                <h2 id="dashProtein">0 g</h2>
                <small>Today's total</small>
            </div>

            <div class="dashboard-card">
                <small>Carbohydrates</small>
                <h2 id="dashCarbs">0 g</h2>
                <small>Today's total</small>
            </div>

            <div class="dashboard-card">
                <small>Fat</small>
                <h2 id="dashFat">0 g</h2>
                <small>Today's total</small>
            </div>

            <div class="dashboard-card">
                <small>Meals logged</small>
                <h2 id="dashMeals">0</h2>
                <small>Today's meals</small>
            </div>
        </div>

        <div style="margin-top:20px;">
            <div style="
                display:flex;
                justify-content:space-between;
                margin-bottom:8px;
                gap:10px;
            ">
                <b>Daily calorie progress</b>
                <span id="dashPercentage">0%</span>
            </div>

            <div style="
                height:10px;
                border-radius:20px;
                background:#e5e7eb;
                overflow:hidden;
            ">
                <div id="dashProgress" style="
                    height:100%;
                    width:0%;
                    background:#548b68;
                    border-radius:20px;
                    transition:width .3s;
                "></div>
            </div>

            <small id="dashTarget" style="
                display:block;
                margin-top:8px;
            ">
                Target: 2000 kcal
            </small>
        </div>

        <p id="dashboardMessage" style="margin-top:12px;"></p>
    `;

    const style = document.createElement("style");

    style.textContent = `
        .dashboard-card {
            padding:15px;
            border-radius:12px;
            background:var(--surface,#f5f7f5);
            border:1px solid var(--border,#e5e7eb);
        }

        .dashboard-card h2 {
            margin:10px 0 5px;
            font-size:24px;
        }

        .dashboard-card small {
            opacity:.75;
        }
    `;

    document.head.appendChild(style);

    $("logs").insertAdjacentElement(
        "beforebegin",
        dashboard
    );

    $("dashboardRefresh").onclick = loadDashboard;
}


// --------------------------------------------------
// LOAD DAILY DASHBOARD
// --------------------------------------------------

async function loadDashboard() {
    try {
        const d = await request("/api/dashboard/today");

        $("dashboardDate").textContent =
            d.date || "Today";

        $("dashCalories").textContent =
            Math.round(d.calories || 0);

        $("dashProtein").textContent =
            Number(d.protein || 0).toFixed(1) + " g";

        $("dashCarbs").textContent =
            Number(d.carbohydrates || 0).toFixed(1) + " g";

        $("dashFat").textContent =
            Number(d.fat || 0).toFixed(1) + " g";

        $("dashMeals").textContent =
            d.total_meals || 0;

        const target = Number(d.calorie_target || 2000);

        const percentage = Math.min(
            100,
            Number(d.calories || 0) / target * 100
        );

        $("dashPercentage").textContent =
            percentage.toFixed(1) + "%";

        $("dashProgress").style.width =
            percentage + "%";

        $("dashTarget").textContent =
            `Target: ${target} kcal`;

        $("dashboardMessage").textContent =
            d.total_meals
                ? "Your daily nutrition summary is updated."
                : "No meals logged today. Analyze a food and save it to start tracking.";

    } catch {
        $("dashboardMessage").textContent =
            "Could not load today's nutrition summary.";
    }
}


// --------------------------------------------------
// NUTRITION REPORTS UI
// --------------------------------------------------

function createReports() {
    if ($("nutritionReports")) return;

    const section = document.createElement("section");

    section.id = "nutritionReports";

    section.style.cssText = `
        margin:24px 0;
        padding:22px;
        border-radius:16px;
        background:var(--card,#ffffff);
        border:1px solid var(--border,#e5e7eb);
    `;

    section.innerHTML = `
        <div style="margin-bottom:20px;">
            <small>YOUR PROGRESS</small>
            <h2 style="margin:5px 0;">Nutrition reports</h2>
            <p style="margin:0;">Your last 7 days of saved meals</p>
        </div>

        <h3>Weekly calorie intake</h3>

        <div id="weeklyChart" style="
            display:flex;
            align-items:flex-end;
            justify-content:space-around;
            gap:12px;
            height:180px;
            padding:15px 5px 0;
            border-bottom:1px solid var(--border,#ddd);
        "></div>

        <h3 style="margin-top:28px;">Macronutrient summary</h3>

        <div id="weeklyMacros"></div>

        <p id="reportMessage" style="margin-top:15px;"></p>
    `;

    const style = document.createElement("style");

    style.textContent = `
        .report-day {
            flex:1;
            height:100%;
            display:flex;
            flex-direction:column;
            justify-content:flex-end;
            align-items:center;
            gap:7px;
            min-width:0;
        }

        .report-bar {
            width:min(35px,75%);
            min-height:2px;
            background:#548b68;
            border-radius:7px 7px 0 0;
            transition:height .3s;
        }

        .report-day small {
            font-size:11px;
        }

        .report-macro {
            margin:15px 0;
        }

        .report-track {
            height:10px;
            background:#e8ece8;
            border-radius:20px;
            overflow:hidden;
            margin-top:7px;
        }

        .report-fill {
            height:100%;
            background:#548b68;
            border-radius:20px;
        }
    `;

    document.head.appendChild(style);

    $("logs").insertAdjacentElement(
        "beforebegin",
        section
    );
}


// --------------------------------------------------
// INDIA DATE HELPERS FOR REPORTS
// --------------------------------------------------

function indiaDateKey(date = new Date()) {
    const parts = new Intl.DateTimeFormat("en-CA", {
        timeZone: "Asia/Kolkata",
        year: "numeric",
        month: "2-digit",
        day: "2-digit"
    }).formatToParts(date);

    const get = type =>
        parts.find(p => p.type === type).value;

    return `${get("year")}-${get("month")}-${get("day")}`;
}


function getMealIndiaDate(createdAt) {
    if (!createdAt) return null;

    let value = String(createdAt);

    // Database timestamps are UTC without a timezone suffix.
    if (!/Z$|[+-]\d{2}:\d{2}$/.test(value)) {
        value += "Z";
    }

    const date = new Date(value);

    if (Number.isNaN(date.getTime())) {
        return null;
    }

    return indiaDateKey(date);
}


// --------------------------------------------------
// RENDER WEEKLY NUTRITION REPORTS
// --------------------------------------------------

function renderReports(rows) {
    if (!$("nutritionReports")) return;

    const todayKey = indiaDateKey();

    const [year, month, day] =
        todayKey.split("-").map(Number);

    const todayUTC = new Date(
        Date.UTC(year, month - 1, day)
    );

    const days = [];

    for (let i = 6; i >= 0; i--) {
        const date = new Date(todayUTC);

        date.setUTCDate(date.getUTCDate() - i);

        const key = date.toISOString().slice(0, 10);

        days.push({
            key,
            label: date.toLocaleDateString("en-IN", {
                weekday: "short",
                timeZone: "UTC"
            }),
            calories: 0
        });
    }

    const dayMap = new Map(
        days.map(d => [d.key, d])
    );

    const totals = {
        protein: 0,
        carbohydrates: 0,
        fat: 0
    };

    rows.forEach(meal => {
        const key = getMealIndiaDate(meal.created_at);

        const day = dayMap.get(key);

        if (!day) return;

        day.calories += Number(meal.calories || 0);

        totals.protein += Number(meal.protein || 0);
        totals.carbohydrates += Number(meal.carbohydrates || 0);
        totals.fat += Number(meal.fat || 0);
    });

    const maxCalories = Math.max(
        ...days.map(d => d.calories),
        1
    );

    $("weeklyChart").innerHTML = days.map(day => {
        const height = day.calories
            ? Math.max(
                4,
                day.calories / maxCalories * 125
            )
            : 2;

        return `
            <div class="report-day">
                <small>${Math.round(day.calories)}</small>

                <div
                    class="report-bar"
                    style="height:${height}px;"
                    title="${Math.round(day.calories)} kcal"
                ></div>

                <small>${day.label}</small>
            </div>
        `;
    }).join("");

    const maxMacro = Math.max(
        totals.protein,
        totals.carbohydrates,
        totals.fat,
        1
    );

    const macroItems = [
        ["Protein", totals.protein],
        ["Carbohydrates", totals.carbohydrates],
        ["Fat", totals.fat]
    ];

    $("weeklyMacros").innerHTML = macroItems.map(
        ([name, value]) => `
            <div class="report-macro">
                <div style="
                    display:flex;
                    justify-content:space-between;
                ">
                    <b>${name}</b>
                    <span>${value.toFixed(1)} g</span>
                </div>

                <div class="report-track">
                    <div
                        class="report-fill"
                        style="width:${value / maxMacro * 100}%"
                    ></div>
                </div>
            </div>
        `
    ).join("");

    $("reportMessage").textContent = rows.length
        ? "Reports are calculated from your saved meal records for the last 7 days."
        : "Save some meals to generate your nutrition reports.";
}


// --------------------------------------------------
// SAVE MEAL
// --------------------------------------------------

$("save").onclick = async () => {
    if (!current) return;

    try {
        await request(
            "/api/logs",
            {
                method: "POST",
                headers: {
                    "Content-Type": "application/json"
                },
                body: JSON.stringify({
                    food_name: current.food_name,
                    serving_grams: current.serving_grams,
                    nutrients: current.nutrients
                })
            }
        );

        notify("Meal saved.");

        loadLogs();

    } catch (e) {
        notify(e.message);
    }
};


// --------------------------------------------------
// LOAD MEAL HISTORY AND REPORTS
// --------------------------------------------------

async function loadLogs() {
    try {
        const rows = await request("/api/logs");

        $("logs").innerHTML = rows.length
            ? rows.map(x => `
                <div class="log-row">
                    <div>
                        <b>${safe(x.food_name)}</b>

                        <small>
                            ${new Date(
                                x.created_at + "Z"
                            ).toLocaleString("en-IN", {
                                timeZone: "Asia/Kolkata"
                            })}
                        </small>
                    </div>

                    <div class="log-right">
                        ${Math.round(x.calories)} kcal

                        <small>
                            ${x.serving_grams} g ·
                            ${Number(x.protein).toFixed(1)} g protein
                        </small>

                        <button data-remove="${x.id}">
                            Remove
                        </button>
                    </div>
                </div>
            `).join("")
            : "No meals saved yet. Analyze a food and tap + to add it here.";

        // Update reports and daily dashboard.
        renderReports(rows);

    } catch {
        $("logs").textContent =
            "Could not load meal history.";

        $("reportMessage").textContent =
            "Could not load nutrition reports.";
    }

    loadDashboard();
}


// --------------------------------------------------
// DELETE MEAL
// --------------------------------------------------

$("logs").onclick = async e => {
    const b = e.target.closest("[data-remove]");

    if (!b) return;

    try {
        await request(
            "/api/logs/" + b.dataset.remove,
            {
                method: "DELETE"
            }
        );

        notify("Meal removed.");

        loadLogs();

    } catch (err) {
        notify(err.message);
    }
};


// --------------------------------------------------
// REFRESH HISTORY
// --------------------------------------------------

$("refresh").onclick = loadLogs;


// --------------------------------------------------
// ANALYZE ANOTHER FOOD
// --------------------------------------------------

$("another").onclick = () => {
    current = null;

    $("result").classList.add("hidden");
    $("empty").classList.remove("hidden");

    $("empty").querySelector("b").textContent =
        "Your plate, decoded.";

    $("empty").querySelector("p").textContent =
        "Enter a food name or upload a photo to see calories, macros and more.";
};


// --------------------------------------------------
// INITIALIZE APPLICATION
// --------------------------------------------------

(async () => {
    createDashboard();
    createReports();

    try {
        const h = await request("/api/health");

        $("apiStatus").textContent =
            h.photo_ai_enabled
                ? "AI services ready"
                : "Database ready";

    } catch {
        $("apiStatus").textContent =
            "Server unavailable";
    }

    loadLogs();

})();
