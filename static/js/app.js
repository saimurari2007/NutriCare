/* NutriCare Frontend Interactions, Accessible Dialogs & Charts */
(function () {
  "use strict";

  // 1. Mobile Navigation Drawer
  const sidebar = document.getElementById("app-sidebar");
  const backdrop = document.getElementById("sidebar-backdrop");
  const navToggle = document.getElementById("mobile-nav-toggle");

  function setDrawerOpen(open) {
    if (!sidebar || !backdrop || !navToggle) return;
    sidebar.classList.toggle("is-open", open);
    backdrop.classList.toggle("is-open", open);
    navToggle.setAttribute("aria-expanded", open ? "true" : "false");
    if (open) {
      const firstLink = sidebar.querySelector(".nav-link");
      if (firstLink) firstLink.focus();
    } else {
      navToggle.focus();
    }
  }

  if (navToggle) {
    navToggle.addEventListener("click", () => {
      const isOpen = sidebar.classList.contains("is-open");
      setDrawerOpen(!isOpen);
    });
  }
  if (backdrop) {
    backdrop.addEventListener("click", () => setDrawerOpen(false));
  }
  document.addEventListener("keydown", (e) => {
    if (e.key === "Escape" && sidebar && sidebar.classList.contains("is-open")) {
      setDrawerOpen(false);
    }
  });

  // 2. Dismissible Flash Notifications
  document.querySelectorAll("[data-dismiss-flash]").forEach((btn) => {
    btn.addEventListener("click", () => {
      const item = btn.closest(".flash-item");
      if (item) item.remove();
    });
  });

  // 3. Generic Dialog Helpers (focus management via native <dialog>)
  let lastOpener = null;

  function openDialog(dialogId, openerEl) {
    const dlg = document.getElementById(dialogId);
    if (!dlg) return;
    lastOpener = openerEl || document.activeElement;
    if (!dlg.open) {
      dlg.showModal();
    }
    const errSummary = dlg.querySelector(".error-summary");
    if (errSummary) {
      errSummary.focus();
    } else {
      const firstInput = dlg.querySelector("input:not([type=hidden]), select, textarea, button:not([data-close-dialog])");
      if (firstInput) firstInput.focus();
    }
  }

  function closeDialog(dialogId) {
    const dlg = document.getElementById(dialogId);
    if (dlg && dlg.open) {
      dlg.close();
      if (lastOpener && typeof lastOpener.focus === "function") {
        lastOpener.focus();
      }
    }
  }

  document.querySelectorAll("[data-open-dialog]").forEach((btn) => {
    btn.addEventListener("click", () => openDialog(btn.dataset.openDialog, btn));
  });

  document.querySelectorAll("[data-close-dialog]").forEach((btn) => {
    btn.addEventListener("click", () => closeDialog(btn.dataset.closeDialog));
  });

  document.querySelectorAll("dialog.modal").forEach((dlg) => {
    dlg.addEventListener("click", (e) => {
      if (e.target === dlg) closeDialog(dlg.id);
    });
  });

  // 4. Accessible Confirmation Dialog for Destructive Forms
  const confirmDlg = document.getElementById("confirm-dialog");
  const confirmTitle = document.getElementById("confirm-dialog-title");
  const confirmMsg = document.getElementById("confirm-dialog-message");
  const confirmAccept = document.getElementById("confirm-dialog-accept");
  let pendingConfirmForm = null;

  document.querySelectorAll("form[data-confirm-message]").forEach((form) => {
    form.addEventListener("submit", (e) => {
      if (form.dataset.confirmed === "true") return;
      e.preventDefault();
      pendingConfirmForm = form;
      if (confirmTitle) confirmTitle.textContent = form.dataset.confirmTitle || "Confirm action";
      if (confirmMsg) confirmMsg.textContent = form.dataset.confirmMessage || "Are you sure?";
      if (confirmAccept) confirmAccept.textContent = form.dataset.confirmLabel || "Confirm";
      openDialog("confirm-dialog", e.submitter || document.activeElement);
    });
  });

  if (confirmAccept) {
    confirmAccept.addEventListener("click", () => {
      if (pendingConfirmForm) {
        pendingConfirmForm.dataset.confirmed = "true";
        const formToSubmit = pendingConfirmForm;
        pendingConfirmForm = null;
        if (confirmDlg && confirmDlg.open) confirmDlg.close();
        formToSubmit.submit();
      }
    });
  }

  // 5. Children Create / Edit Modal Wiring
  document.querySelectorAll("[data-open-child-create]").forEach((btn) => {
    btn.addEventListener("click", () => {
      const form = document.getElementById("child-form");
      if (!form) return;
      form.reset();
      document.getElementById("child-form-action").value = "create";
      document.getElementById("child-form-id").value = "";
      document.getElementById("child-modal-title").textContent = "Register New Child";
      document.getElementById("child-submit-btn").textContent = "Register Child";
      document.getElementById("child-caregiver_relation").value = "Parent / Guardian";
      clearFormErrors(form);
      openDialog("child-modal", btn);
    });
  });

  document.querySelectorAll("[data-open-child-edit]").forEach((btn) => {
    btn.addEventListener("click", () => {
      const form = document.getElementById("child-form");
      if (!form) return;
      document.getElementById("child-form-action").value = "update";
      document.getElementById("child-form-id").value = btn.dataset.id || "";
      document.getElementById("child-modal-title").textContent = "Edit Child Profile";
      document.getElementById("child-submit-btn").textContent = "Save Changes";
      document.getElementById("child-full_name").value = btn.dataset.fullName || "";
      document.getElementById("child-dob").value = btn.dataset.dob || "";
      document.getElementById("child-sex").value = btn.dataset.sex || "";
      document.getElementById("child-caregiver_name").value = btn.dataset.caregiverName || "";
      document.getElementById("child-caregiver_relation").value = btn.dataset.caregiverRelation || "Parent / Guardian";
      document.getElementById("child-contact_phone").value = btn.dataset.contactPhone || "";
      document.getElementById("child-notes").value = btn.dataset.notes || "";
      clearFormErrors(form);
      openDialog("child-modal", btn);
    });
  });

  // 6. Growth Create / Edit Modal Wiring
  document.querySelectorAll("[data-open-growth-create]").forEach((btn) => {
    btn.addEventListener("click", () => {
      const form = document.getElementById("growth-form");
      if (!form) return;
      document.getElementById("growth-form-action").value = "create";
      document.getElementById("growth-form-id").value = "";
      document.getElementById("growth-modal-title").textContent = "Add Growth Measurement";
      document.getElementById("growth-submit-btn").textContent = "Save Measurement";
      document.getElementById("growth-weight_kg").value = "";
      document.getElementById("growth-height_cm").value = "";
      document.getElementById("growth-notes").value = "";
      clearFormErrors(form);
      openDialog("growth-modal", btn);
    });
  });

  document.querySelectorAll("[data-open-growth-edit]").forEach((btn) => {
    btn.addEventListener("click", () => {
      const form = document.getElementById("growth-form");
      if (!form) return;
      document.getElementById("growth-form-action").value = "update";
      document.getElementById("growth-form-id").value = btn.dataset.id || "";
      document.getElementById("growth-modal-title").textContent = "Edit Growth Measurement";
      document.getElementById("growth-submit-btn").textContent = "Save Changes";
      document.getElementById("growth-child_id").value = btn.dataset.childId || "";
      document.getElementById("growth-recorded_date").value = btn.dataset.recordedDate || "";
      document.getElementById("growth-weight_kg").value = btn.dataset.weightKg || "";
      document.getElementById("growth-height_cm").value = btn.dataset.heightCm || "";
      document.getElementById("growth-notes").value = btn.dataset.notes || "";
      clearFormErrors(form);
      openDialog("growth-modal", btn);
    });
  });

  // 7. Inventory Create / Edit / Stock Adjust Modal Wiring
  document.querySelectorAll("[data-open-inventory-create]").forEach((btn) => {
    btn.addEventListener("click", () => {
      const form = document.getElementById("inventory-form");
      if (!form) return;
      form.reset();
      document.getElementById("inv-form-action").value = "create";
      document.getElementById("inv-form-id").value = "";
      document.getElementById("inventory-modal-title").textContent = "Add Food Item";
      document.getElementById("inv-submit-btn").textContent = "Add Item";
      clearFormErrors(form);
      openDialog("inventory-modal", btn);
    });
  });

  document.querySelectorAll("[data-open-inventory-edit]").forEach((btn) => {
    btn.addEventListener("click", () => {
      const form = document.getElementById("inventory-form");
      if (!form) return;
      document.getElementById("inv-form-action").value = "update";
      document.getElementById("inv-form-id").value = btn.dataset.id || "";
      document.getElementById("inventory-modal-title").textContent = "Edit Food Item";
      document.getElementById("inv-submit-btn").textContent = "Save Changes";
      document.getElementById("inv-item_name").value = btn.dataset.itemName || "";
      document.getElementById("inv-category").value = btn.dataset.category || "Grains";
      document.getElementById("inv-quantity").value = btn.dataset.quantity || "0";
      document.getElementById("inv-unit").value = btn.dataset.unit || "kg";
      document.getElementById("inv-min_stock").value = btn.dataset.minStock || "0";
      document.getElementById("inv-notes").value = btn.dataset.notes || "";
      clearFormErrors(form);
      openDialog("inventory-modal", btn);
    });
  });

  document.querySelectorAll("[data-open-stock-adjust]").forEach((btn) => {
    btn.addEventListener("click", () => {
      const form = document.getElementById("stock-adjust-form");
      if (!form) return;
      form.action = `/inventory/${btn.dataset.id}/adjust`;
      document.getElementById("adjust-item-label").textContent = btn.dataset.name || "";
      document.getElementById("adjust-current-qty").textContent = `${btn.dataset.qty} ${btn.dataset.unit}`;
      document.getElementById("adjust-unit-label").textContent = btn.dataset.unit || "units";
      document.getElementById("adjust-amount").value = "";
      document.getElementById("adjust-note").value = "";
      openDialog("stock-adjust-modal", btn);
    });
  });

  function clearFormErrors(form) {
    form.querySelectorAll("[aria-invalid='true']").forEach((el) => {
      el.setAttribute("aria-invalid", "false");
    });
    form.querySelectorAll(".field-error").forEach((el) => {
      el.textContent = "";
    });
    const summary = form.querySelector(".error-summary");
    if (summary) summary.remove();
  }

  // Client-side validation on blur (after input) and before submit
  document.querySelectorAll("dialog.modal form").forEach((form) => {
    form.addEventListener("submit", (e) => {
      if (form.id === "stock-adjust-form") return;
      const requiredFields = form.querySelectorAll("[required]");
      let firstBad = null;
      requiredFields.forEach((field) => {
        const val = (field.value || "").trim();
        const errSpan = document.getElementById(`err-${field.id}`) || field.parentElement.querySelector(".field-error");
        if (!val || !field.checkValidity()) {
          field.setAttribute("aria-invalid", "true");
          if (errSpan && !errSpan.textContent) {
            errSpan.textContent = field.validationMessage || "This field is required.";
          }
          if (!firstBad) firstBad = field;
        } else {
          field.setAttribute("aria-invalid", "false");
          if (errSpan) errSpan.textContent = "";
        }
      });
      if (firstBad) {
        e.preventDefault();
        firstBad.focus();
      }
    });

    form.querySelectorAll("input, select, textarea").forEach((field) => {
      field.addEventListener("input", () => {
        if (field.getAttribute("aria-invalid") === "true" && field.checkValidity() && (field.value || "").trim() !== "") {
          field.setAttribute("aria-invalid", "false");
          const errSpan = document.getElementById(`err-${field.id}`) || field.parentElement.querySelector(".field-error");
          if (errSpan) errSpan.textContent = "";
        }
      });
    });
  });

  // 8. Re-open Modals on Server Validation Error or ?new=1
  const pageData = window.NUTRICARE_PAGE_DATA || {};
  if (pageData.type === "children" && pageData.openModal) {
    openDialog("child-modal");
  }
  if (pageData.type === "child_detail" && pageData.openEditModal) {
    openDialog("edit-child-modal");
  }
  if (pageData.type === "growth" && pageData.openModal) {
    openDialog("growth-modal");
  }
  if (pageData.type === "inventory" && pageData.openModal) {
    openDialog("inventory-modal");
  }

  // 9. Chart.js Visualizations (100% real saved data)
  if (typeof Chart !== "undefined") {
    Chart.defaults.font.family = "'Source Sans 3', 'Segoe UI', system-ui, sans-serif";
    Chart.defaults.color = "#52605B";

    const baseGrid = { color: "#E5E1D8" };

    if (pageData.type === "dashboard" && pageData.charts) {
      const c = pageData.charts;
      const ageCanvas = document.getElementById("dashboardAgeChart");
      if (ageCanvas) {
        new Chart(ageCanvas, {
          type: "bar",
          data: {
            labels: c.age_labels,
            datasets: [{
              label: "Registered Children",
              data: c.age_values,
              backgroundColor: "#15803D",
              borderRadius: 6,
              maxBarThickness: 44
            }]
          },
          options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: { legend: { display: false } },
            scales: {
              y: { beginAtZero: true, ticks: { precision: 0 }, grid: baseGrid },
              x: { grid: { display: false } }
            }
          }
        });
      }

      const trendCanvas = document.getElementById("dashboardTrendChart");
      if (trendCanvas) {
        new Chart(trendCanvas, {
          type: "line",
          data: {
            labels: c.trend_labels,
            datasets: [{
              label: "Growth Check-ins",
              data: c.trend_values,
              borderColor: "#0F766E",
              backgroundColor: "rgba(15, 118, 110, 0.12)",
              fill: true,
              tension: 0.28,
              pointRadius: 4,
              pointBackgroundColor: "#0F766E"
            }]
          },
          options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: { legend: { display: false } },
            scales: {
              y: { beginAtZero: true, ticks: { precision: 0 }, grid: baseGrid },
              x: { grid: { display: false } }
            }
          }
        });
      }
    }

    if (pageData.type === "child_detail" && pageData.charts && pageData.charts.dates.length > 0) {
      const c = pageData.charts;
      const wCanvas = document.getElementById("childWeightChart");
      if (wCanvas) {
        new Chart(wCanvas, {
          type: "line",
          data: {
            labels: c.dates,
            datasets: [{
              label: "Weight (kg)",
              data: c.weights,
              borderColor: "#15803D",
              backgroundColor: "rgba(21, 128, 61, 0.12)",
              fill: true,
              tension: 0.25,
              pointRadius: 4
            }]
          },
          options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: { legend: { display: false } },
            scales: { y: { grid: baseGrid }, x: { grid: { display: false } } }
          }
        });
      }
      const hCanvas = document.getElementById("childHeightChart");
      if (hCanvas) {
        new Chart(hCanvas, {
          type: "line",
          data: {
            labels: c.dates,
            datasets: [{
              label: "Height (cm)",
              data: c.heights,
              borderColor: "#0F766E",
              backgroundColor: "rgba(15, 118, 110, 0.12)",
              fill: true,
              tension: 0.25,
              pointRadius: 4
            }]
          },
          options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: { legend: { display: false } },
            scales: { y: { grid: baseGrid }, x: { grid: { display: false } } }
          }
        });
      }
    }

    if (pageData.type === "growth" && pageData.charts) {
      const c = pageData.charts;
      if (pageData.chartMode === "child" && c.labels.length > 0) {
        const gw = document.getElementById("growthWeightChart");
        const gh = document.getElementById("growthHeightChart");
        if (gw) {
          new Chart(gw, {
            type: "line",
            data: {
              labels: c.labels,
              datasets: [{
                label: "Weight (kg)",
                data: c.weights,
                borderColor: "#15803D",
                backgroundColor: "rgba(21, 128, 61, 0.12)",
                fill: true,
                tension: 0.25,
                pointRadius: 4
              }]
            },
            options: {
              responsive: true,
              maintainAspectRatio: false,
              scales: { y: { grid: baseGrid }, x: { grid: { display: false } } }
            }
          });
        }
        if (gh) {
          new Chart(gh, {
            type: "line",
            data: {
              labels: c.labels,
              datasets: [{
                label: "Height (cm)",
                data: c.heights,
                borderColor: "#0F766E",
                backgroundColor: "rgba(15, 118, 110, 0.12)",
                fill: true,
                tension: 0.25,
                pointRadius: 4
              }]
            },
            options: {
              responsive: true,
              maintainAspectRatio: false,
              scales: { y: { grid: baseGrid }, x: { grid: { display: false } } }
            }
          });
        }
      } else if (pageData.chartMode === "centre") {
        const gc = document.getElementById("growthCentreChart");
        if (gc) {
          new Chart(gc, {
            type: "bar",
            data: {
              labels: c.labels,
              datasets: [{
                label: "Measurements Logged",
                data: c.counts,
                backgroundColor: "#0F766E",
                borderRadius: 6,
                maxBarThickness: 44
              }]
            },
            options: {
              responsive: true,
              maintainAspectRatio: false,
              plugins: { legend: { display: false } },
              scales: {
                y: { beginAtZero: true, ticks: { precision: 0 }, grid: baseGrid },
                x: { grid: { display: false } }
              }
            }
          });
        }
      }
    }
  }
})();
