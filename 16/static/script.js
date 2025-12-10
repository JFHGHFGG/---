// static/script.js
document.addEventListener("DOMContentLoaded", () => {

let currentSystem = null;

const systemsList = document.getElementById("systemsList");

fetch("/api/userinfo")
  .then(r => r.json())
  .then(u => {
    if (!u.is_admin) {
      const btn = document.getElementById("addDeviceBtn");
      if (btn) btn.style.display = "none";
    }
  });

// טעינת מערכות לתוך החלונית
async function loadSystems() {
  try {
    const res = await fetch("/api/systems");
    if (!res.ok) return;
    const systems = await res.json();

    systemsList.innerHTML = systems.map(name => `
      <button class="small" style="width:100%; margin-bottom:8px;"
              onclick="openSystem('${name}')">
        מערכת: ${name}
      </button>
    `).join("");
  } catch (e) {
    systemsList.innerHTML = "<p style='color:red;'>שגיאה בטעינת מערכות</p>";
  }
}

window.openSystem = async function(username) {

currentSystem = username;

  try {
    // טוען את הקובץ של המשתמש
    const res = await fetch(`/api/get_user_system/${username}`);
    const data = await res.json();

    // כותרת החלון
    document.getElementById("bigWindowTitle").textContent = "מערכת: " + username;

    // יצירת רשימה טקסטואלית
    let html = "<ul style='list-style:none; padding:0;'>";

   data.forEach(item => {
  html += `
    <li style="padding:8px 0; border-bottom:1px solid #ddd; display:flex; justify-content:space-between; align-items:center;">
      <div>
        <strong>${item.name}</strong>
        <span style="margin-right:10px; font-weight:bold; color:${item.state ? 'green' : 'red'};">
          ${item.state ? "דלוק" : "כבוי"}
        </span>
      </div>

      <button class="deleteContactBtn"
              data-id="${item.id}"
              style="background:#d9534f; color:white; border:none; padding:5px 10px; border-radius:6px; cursor:pointer;">
        מחק
      </button>
    </li>
  `;
});


    html += "</ul>";

    // הכנסה למסך
    document.getElementById("bigSystemDetails").innerHTML = html;

// הפעלת כפתור מחיקה לכל קונטקטור בחלון הגדול
document.querySelectorAll(".deleteContactBtn").forEach(btn => {
  btn.addEventListener("click", async () => {
    const id = btn.dataset.id;

    if (!confirm("למחוק את הקונטקטור הזה?")) return;

    try {
const res = await fetch(`/api/admin_delete_device/${currentSystem}/${id}`, {
        method: "DELETE"
      });
      const data = await res.json();

      if (data.success) {
        showToast("נמחק בהצלחה 🗑️");
        openSystem(currentSystem); // ריענון הרשימה אחרי מחיקה
      } else {
        showToast("שגיאה במחיקה ❌", true);
      }
    } catch (e) {
      showToast("שגיאה בתקשורת ❌", true);
    }
  });
});

    // הצגת החלון הגדול
    document.getElementById("bigWindow").classList.remove("hidden");

  } catch (err) {
    console.error("Error:", err);
    document.getElementById("bigSystemDetails").innerHTML =
      "<p style='color:red;'>שגיאה בטעינת המערכת</p>";
  }
};

// פתיחת החלונית החדשה
document.getElementById("addDeviceBtn").addEventListener("click", () => {
  document.getElementById("newPopup").classList.remove("hidden");
});

// סגירת החלונית
document.getElementById("closeNewPopup").addEventListener("click", () => {
  document.getElementById("newPopup").classList.add("hidden");
});

// מעבר לניהול משתמשים
document.getElementById("openUsersPanel").addEventListener("click", () => {
  window.location.href = "/admin";
});

document.getElementById("systemManagerBtn").addEventListener("click", () => {
  loadSystems();  
  document.getElementById("systemsPopup").classList.remove("hidden");
});

document.getElementById("closeSystemsPopup").addEventListener("click", () => {
  document.getElementById("systemsPopup").classList.add("hidden");
});

document.getElementById("closeBigWindow").addEventListener("click", () => {
  document.getElementById("bigWindow").classList.add("hidden");
});

document.getElementById("saveNewContact").addEventListener("click", async () => {

  const name = document.getElementById("newContactName").value.trim();
  const pin = document.getElementById("newContactPin").value.trim();

  if (!name || !pin) {
    alert("אנא מלא שם ופין");
    return;
  }

  const payload = {
    name,
    pin: Number(pin),
    state: false
  };

  const res = await fetch(`/api/add_contact/${currentSystem}`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload)
  });

  const data = await res.json();

  if (data.success) {
    document.getElementById("addContactModal").classList.add("hidden");

    // לרענן מחדש את הרשימה בחלון הגדול
    openSystem(currentSystem);
  } else {
    alert("שגיאה בשמירה");
  }
});

  // === Elements ===
  const deviceContainer = document.getElementById("deviceContainer");
  const liveClock = document.getElementById("liveClock");
  const modal = document.getElementById("modal");
  const fixedTab = document.getElementById("fixedTab");
  const smartTab = document.getElementById("smartTab");
  const advancedTab = document.getElementById("advancedTab");
  const monthlyTab = document.getElementById("monthlyTab");
  const fixedStart = document.getElementById("fixedStart");
  const fixedEnd = document.getElementById("fixedEnd");
  const citySearch = document.getElementById("citySearch");
  const citiesList = document.getElementById("citiesList");
  const eventOn = document.getElementById("eventOn");
  const onOffset = document.getElementById("onOffset");
  const eventOff = document.getElementById("eventOff");
  const offOffset = document.getElementById("offOffset");
  const saveSchedBtn = document.getElementById("saveSched");
  const clearSchedBtn = document.getElementById("clearSched");
  const closeModalBtn = document.getElementById("closeModal");
  const advSensor = document.getElementById("advSensor");
  const advOnBelow = document.getElementById("advOnBelow");
  const advOffAbove = document.getElementById("advOffAbove");

  // monthly inputs
  const startDay = document.getElementById("startDay");
  const endDay = document.getElementById("endDay");
  const specificDays = document.getElementById("specificDays");
  const monthsList = document.getElementById("monthsList");
  const monthlyStartTime = document.getElementById("monthlyStartTime");
  const monthlyEndTime = document.getElementById("monthlyEndTime");

  // rename modal
  const renameModal = document.getElementById("renameModal");
  const renameInput = document.getElementById("renameInput");
  const renameSave = document.getElementById("renameSave");
  const renameCancel = document.getElementById("renameCancel");

  // settings
  const settingsToggle = document.getElementById("settingsToggle");
  const settingsDrawer = document.getElementById("settingsDrawer");
  const closeDrawer = document.getElementById("closeDrawer");
  const drawerLang = document.getElementById("drawerLang");
  const drawerPoll = document.getElementById("drawerPoll");
  const drawerPrimaryColor = document.getElementById("drawerPrimaryColor");
  const toastEl = document.getElementById("toast");
  const appTitleEl = document.getElementById("appTitle");

  // state
  let devices = [];
  let editingDeviceId = null;
  let renameTargetId = null;
  let activeTab = "fixed";
  let simulatedSensors = { temp: 24.3, humidity: 45, light: 300 };
  let settings = { theme: "dark", primaryColor: "#d4af37", lang: "he", poll: 1500 };

  // i18n
  const I18N = {
    he: {
      appTitle: "בקר חכם - ניהול קונטקטורים",
      on: "דלוק",
      off: "כבוי",
      noSchedule: "אין שעון",
      fixed: "שעון רגיל",
      smart: "שעון חכם",
      advanced: "שעון מתקדם",
      monthly: "שעון חודשי",
      sensorLabel: "קריאת חיישן"
    },
    en: {
      appTitle: "Smart Controller - Contactors",
      on: "ON",
      off: "OFF",
      noSchedule: "No schedule",
      fixed: "Fixed Schedule",
      smart: "Smart (Sunrise/Sunset)",
      advanced: "Advanced (Sensors)",
      monthly: "Monthly",
      sensorLabel: "Sensor Value"
    }
  };

  // apply settings
  function applySettingsToUI() {
    document.body.classList.toggle("dark", settings.theme === "dark");
    document.documentElement.style.setProperty("--gold", settings.primaryColor || "#d4af37");
    drawerLang.value = settings.lang || "he";
    drawerPoll.value = ((settings.poll || 1500) / 1000);
    drawerPrimaryColor.value = settings.primaryColor || "#d4af37";
    appTitleEl.textContent = I18N[settings.lang].appTitle || appTitleEl.textContent;
    renderDevices();
  }

  async function loadSettings() {
    try {
      const res = await fetch("/api/settings");
      if (res.ok) {
        const srv = await res.json();
        settings = Object.assign({}, settings, srv);
      }
    } catch (e) {}
    const local = JSON.parse(localStorage.getItem("smart_settings_v1") || "{}");
    settings = Object.assign({}, settings, local);
    applySettingsToUI();
  }

  // load cities
  fetch("/api/cities")
    .then(res => res.json())
    .then(cities => {
      if (Array.isArray(cities)) {
        citiesList.innerHTML = cities.map(c => `<option value="${c.name}">`).join("");
      }
    })
    .catch(() => {});

  // simulate sensors
  function simulateSensorData() {
    simulatedSensors.temp += (Math.random() - 0.5) * 0.2;
    simulatedSensors.humidity += (Math.random() - 0.5);
    simulatedSensors.light += (Math.random() - 0.5) * 5;
  }
  setInterval(simulateSensorData, 2000);

  function escapeHtml(s) {
    return String(s).replace(/[&<>"']/g, (m) => ({
      '&': '&amp;',
      '<': '&lt;',
      '>': '&gt;',
      '"': '&quot;',
      "'": '&#39;'
    }[m]));
  }

  function renderSchedSummary(schedule) {
    if (!schedule) return `<span class="no-sched">${I18N[settings.lang].noSchedule}</span>`;
    if (schedule.mode === "fixed") {
      return `${I18N[settings.lang].fixed}: ${schedule.start || '--'} → ${schedule.end || '--'}`;
    } else if (schedule.mode === "smart") {
      return `${I18N[settings.lang].smart}: ${schedule.city || '--'} | ${schedule.event_on || '--'} (${schedule.on_offset_min || 0}ד’) → ${schedule.event_off || '--'} (${schedule.off_offset_min || 0}ד’)`;
    } else if (schedule.mode === "advanced") {
      const sensorValue = simulatedSensors[schedule.sensor || "temp"];
      return `${I18N[settings.lang].advanced}: ${schedule.sensor || '--'} ${I18N[settings.lang].sensorLabel}: ${sensorValue.toFixed(1)} | הדלקה ≤ ${schedule.on_below ?? '--'} / כיבוי ≥ ${schedule.off_above ?? '--'}`;
    } else if (schedule.mode === "monthly") {
      const sd = schedule.start_day || '--';
      const ed = schedule.end_day || '--';
      const sdtime = schedule.start_time || '--';
      const edtime = schedule.end_time || '--';
      return `${I18N[settings.lang].monthly}: ${sd} → ${ed} (${sdtime} - ${edtime})`;
    }
    return JSON.stringify(schedule);
  }

  function renderDevices() {
    const lang = settings.lang || "he";
    const existing = Array.from(deviceContainer.querySelectorAll(".card"));

    devices.forEach(d => {
      const name = d.name || `קונטקטור ${d.id}`;
      const stateText = d.state ? I18N[lang].on : I18N[lang].off;
      const schedHtml = d.schedule ? renderSchedSummary(d.schedule) : `<span class="no-sched">${I18N[lang].noSchedule}</span>`;
      let card = deviceContainer.querySelector(`.card[data-id="${d.id}"]`);

      if (!card) {
        card = document.createElement("div");
        card.className = "card";
        card.dataset.id = d.id;
        card.innerHTML = `
          <div class="menu" data-id="${d.id}">
            <div class="menu-icon">⋮</div>
            <div class="menu-content">
              <button class="rename">שינוי שם</button>
              <button class="schedule">שעון</button>
            </div>
          </div>
          <h2 class="dev-name">${escapeHtml(name)}</h2>
          <p class="state ${d.state ? 'on' : 'off'}">${stateText}</p>
          <div class="single-btn">
            <button class="smart-toggle ${d.state ? 'on' : 'off'}">${stateText}</button>
          </div>
          <div class="sched-summary">${schedHtml}</div>
        `;
        deviceContainer.appendChild(card);

        const toggleBtn = card.querySelector(".smart-toggle");
        const renameBtn = card.querySelector(".rename");
        const scheduleBtn = card.querySelector(".schedule");

        toggleBtn.addEventListener("click", async () => {
          await fetch("/api/toggle", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ id: d.id })
          });
          await loadDevices();
        });

        renameBtn.addEventListener("click", () => openRenameModal(d.id, d.name));
        scheduleBtn.addEventListener("click", () => openScheduleModal(d));

      } else {
        card.querySelector(".dev-name").textContent = name;
        const stateEl = card.querySelector(".state");
        const toggleBtn = card.querySelector(".smart-toggle");
        stateEl.textContent = stateText;
        stateEl.className = "state " + (d.state ? "on" : "off");
        toggleBtn.textContent = stateText;
        toggleBtn.className = "smart-toggle " + (d.state ? "on" : "off");
        card.querySelector(".sched-summary").innerHTML = schedHtml;
      }
    });

    existing.forEach(c => {
      if (!devices.find(d => String(d.id) === c.dataset.id)) c.remove();
    });
  }

  async function loadDevices() {
    try {
      const res = await fetch("/api/get_status");
      devices = await res.json();
      renderDevices();
    } catch (e) {
      console.warn(e);
    }
  }

  // rename modal
  function openRenameModal(id, currentName) {
    renameTargetId = id;
    renameInput.value = currentName || "";
    renameModal.classList.remove("hidden");
  }

  renameCancel.addEventListener("click", () => renameModal.classList.add("hidden"));

  renameSave.addEventListener("click", async () => {
    const name = renameInput.value.trim();
    if (!name) return showToast("אנא הכנס שם תקף", true);
    try {
      const res = await fetch(`/api/rename/${renameTargetId}`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ name })
      });
      const j = await res.json();
      if (j.success) {
        showToast("שם נשמר בהצלחה ✅");
        renameModal.classList.add("hidden");
        await loadDevices();
      } else showToast(j.message || "שגיאה", true);
    } catch (e) {
      showToast("שגיאה ברשת", true);
    }
  });

  // schedule modal
  window.openScheduleModal = function (device) {
    editingDeviceId = device.id;
    const sched = device.schedule || {};
    document.querySelectorAll(".tab").forEach(t => t.classList.remove("active"));
    const mode = sched.mode || "fixed";
    document.querySelector(`.tab[data-tab="${mode}"]`)?.classList.add("active");
    activeTab = mode;
    showTab(mode);

    fixedStart.value = sched.start || "";
    fixedEnd.value = sched.end || "";
    citySearch.value = sched.city || "";
    eventOn.value = sched.event_on || "sunset";
    onOffset.value = sched.on_offset_min || 0;
    eventOff.value = sched.event_off || "sunrise";
    offOffset.value = sched.off_offset_min || 0;

    // advanced
    advSensor.value = sched.sensor || "temp";
    advOnBelow.value = sched.on_below ?? "";
    advOffAbove.value = sched.off_above ?? "";

    // monthly
    startDay.value = sched.start_day ?? "";
    endDay.value = sched.end_day ?? "";
    specificDays.value = (sched.specific_days || []).join(",");
    monthsList.value = (sched.months || []).join(",");
    monthlyStartTime.value = sched.start_time || "";
    monthlyEndTime.value = sched.end_time || "";

    modal.classList.remove("hidden");
  };

  function showTab(tab) {
    fixedTab.classList.add("hidden");
    smartTab.classList.add("hidden");
    advancedTab.classList.add("hidden");
    monthlyTab.classList.add("hidden");
    if (tab === "fixed") fixedTab.classList.remove("hidden");
    else if (tab === "smart") smartTab.classList.remove("hidden");
    else if (tab === "advanced") advancedTab.classList.remove("hidden");
    else if (tab === "monthly") monthlyTab.classList.remove("hidden");
  }

  document.querySelectorAll(".tab").forEach(t => {
    t.addEventListener("click", () => {
      document.querySelectorAll(".tab").forEach(x => x.classList.remove("active"));
      t.classList.add("active");
      activeTab = t.dataset.tab;
      showTab(activeTab);
    });
  });

  closeModalBtn.addEventListener("click", () => modal.classList.add("hidden"));

  saveSchedBtn.addEventListener("click", async () => {
    if (!editingDeviceId) return;
    let payload = {};

    if (activeTab === "fixed") {
      // days checkboxes
      const days = Array.from(document.querySelectorAll(".daycb"))
        .filter(cb => cb.checked).map(cb => Number(cb.value));
      payload = { mode: "fixed", start: fixedStart.value, end: fixedEnd.value, days: days };
    } else if (activeTab === "smart") {
      const days = Array.from(document.querySelectorAll(".daycb_smart"))
        .filter(cb => cb.checked).map(cb => Number(cb.value));
      payload = {
        mode: "smart",
        city: citySearch.value,
        event_on: eventOn.value,
        on_offset_min: Number(onOffset.value) || 0,
        event_off: eventOff.value,
        off_offset_min: Number(offOffset.value) || 0,
        days: days
      };
    } else if (activeTab === "advanced") {
      const days = Array.from(document.querySelectorAll(".daycb_adv"))
        .filter(cb => cb.checked).map(cb => Number(cb.value));
      payload = {
        mode: "advanced",
        sensor: advSensor.value,
        on_below: advOnBelow.value !== "" ? Number(advOnBelow.value) : null,
        off_above: advOffAbove.value !== "" ? Number(advOffAbove.value) : null,
        days: days
      };
    } else if (activeTab === "monthly") {
      const daysOfWeek = Array.from(document.querySelectorAll(".daycb_month"))
        .filter(cb => cb.checked).map(cb => Number(cb.value));
      const specDays = specificDays.value.split(",").map(x => Number(x.trim())).filter(x => !isNaN(x) && x>=1 && x<=31);
      const monthsArr = monthsList.value.split(",").map(x => Number(x.trim())).filter(x => !isNaN(x) && x>=1 && x<=12);
      payload = {
        mode: "monthly",
        start_day: startDay.value ? Number(startDay.value) : null,
        end_day: endDay.value ? Number(endDay.value) : null,
        specific_days: specDays,
        months: monthsArr,
        start_time: monthlyStartTime.value || null,
        end_time: monthlyEndTime.value || null,
        days: daysOfWeek
      };
    }

    try {
      await fetch(`/api/schedule/${editingDeviceId}`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload)
      });
      showToast("השעון נשמר ✅");
      modal.classList.add("hidden");
      await loadDevices();
    } catch (e) {
      showToast("שגיאה בשמירה ❌", true);
    }
  });

  clearSchedBtn.addEventListener("click", async () => {
    if (!editingDeviceId) return;
    try {
      await fetch(`/api/schedule/${editingDeviceId}`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(null)
      });
      showToast("השעון נוקה ✅");
      modal.classList.add("hidden");
      await loadDevices();
    } catch (e) {
      showToast("שגיאה בניקוי", true);
    }
  });

  // toast + clock
  function showToast(msg, isError = false) {
    toastEl.textContent = msg;
    toastEl.classList.add("show");
    if (isError) toastEl.classList.add("error");
    setTimeout(() => toastEl.classList.remove("show", "error"), 2500);
  }

  function updateClock() {
    const now = new Date();
    liveClock.textContent = now.toLocaleTimeString("he-IL", { hour12: false });
  }

  setInterval(updateClock, 500);
  updateClock();

  // init
  (async () => {
    await loadSettings();
    await loadDevices();
    setInterval(loadDevices, settings.poll || 1500);
  })();

// כפתור חזרה לחלונית ניהול מערכות
document.getElementById("backToSystems").addEventListener("click", () => {
  document.getElementById("bigWindow").classList.add("hidden");
  document.getElementById("systemsPopup").classList.remove("hidden");
});

// פתיחת מודל הוספת קונטקטור
document.getElementById("addContactDummy").addEventListener("click", () => {
  document.getElementById("addContactModal").classList.remove("hidden");
});

document.getElementById("cancelNewContact").addEventListener("click", () => {
  document.getElementById("addContactModal").classList.add("hidden");
});

});

