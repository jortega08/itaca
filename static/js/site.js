document.documentElement.classList.add("js-enabled");

document.addEventListener("DOMContentLoaded", function () {
  var copyButtons = document.querySelectorAll(
    "[data-copy-url], [data-copy-value], [data-copy-target]",
  );
  var promotionEventElements = document.querySelectorAll(
    "[data-promotion-event-url][data-promotion-event-type]",
  );

  copyButtons.forEach(function (button) {
    button.addEventListener("click", function () {
      var text = getCopyText(button);

      if (!text) {
        showCopyStatus(button, "No disponible");
        return;
      }

      copyText(text)
        .then(function () {
          showCopyStatus(button, button.dataset.copySuccess || "Copiado");
        })
        .catch(function () {
          var selected = selectCopyTarget(button);
          showCopyStatus(
            button,
            selected ? "Texto seleccionado" : "Copia el enlace visible",
          );
      });
    });
  });

  promotionEventElements.forEach(function (element) {
    element.addEventListener("click", function () {
      trackPromotionEvent(element);
    });
  });
});

function getCopyText(button) {
  if (button.dataset.copyUrl) {
    return button.dataset.copyUrl;
  }

  if (button.dataset.copyValue) {
    return button.dataset.copyValue;
  }

  if (button.dataset.copyTarget) {
    var target = document.querySelector(button.dataset.copyTarget);
    if (target) {
      return target.value || target.textContent || "";
    }
  }

  return "";
}

function copyText(text) {
  return fallbackCopyText(text).catch(function () {
    if (navigator.clipboard && navigator.clipboard.writeText) {
      return navigator.clipboard.writeText(text);
    }
    throw new Error("Clipboard unavailable");
  });
}

function fallbackCopyText(text) {
  return new Promise(function (resolve, reject) {
    var textarea = document.createElement("textarea");
    textarea.value = text;
    textarea.setAttribute("readonly", "");
    textarea.style.position = "fixed";
    textarea.style.top = "-9999px";
    textarea.style.left = "-9999px";
    document.body.appendChild(textarea);
    textarea.select();

    try {
      var copied = document.execCommand("copy");
      document.body.removeChild(textarea);
      if (copied) {
        resolve();
      } else {
        reject(new Error("Copy command failed"));
      }
    } catch (error) {
      document.body.removeChild(textarea);
      reject(error);
    }
  });
}

function selectCopyTarget(button) {
  if (!button.dataset.copyTarget) {
    return false;
  }

  var target = document.querySelector(button.dataset.copyTarget);
  if (!target || typeof target.select !== "function") {
    return false;
  }

  target.focus();
  target.select();
  return true;
}

function showCopyStatus(button, label) {
  var originalLabel = button.dataset.copyOriginalLabel || button.textContent.trim();
  button.dataset.copyOriginalLabel = originalLabel;
  button.textContent = label;

  window.clearTimeout(button.copyStatusTimeout);
  button.copyStatusTimeout = window.setTimeout(function () {
    button.textContent = originalLabel;
  }, 2200);
}

function trackPromotionEvent(element) {
  if (!window.fetch) {
    return;
  }

  var eventUrl = element.dataset.promotionEventUrl;
  var eventType = element.dataset.promotionEventType;

  if (!eventUrl || !eventType) {
    return;
  }

  window
    .fetch(eventUrl, {
      method: "POST",
      credentials: "same-origin",
      headers: {
        "Content-Type": "application/json",
        "X-Requested-With": "XMLHttpRequest",
      },
      body: JSON.stringify({
        event_type: eventType,
      }),
    })
    .catch(function () {
      // Promotional analytics should never block sharing or copying actions.
    });
}
