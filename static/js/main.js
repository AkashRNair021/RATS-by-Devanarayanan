document.addEventListener('DOMContentLoaded', function () {
  // Set CSS custom property for animated progress bars from data-progress attr
  document.querySelectorAll('.progress-rats .fill').forEach(function (el) {
    var target = el.getAttribute('data-progress') || '20';
    el.style.setProperty('--target-width', target + '%');
  });

  // Auto-dismiss success/info toasts after a few seconds
  document.querySelectorAll('.alert-auto-dismiss').forEach(function (el) {
    setTimeout(function () {
      el.classList.add('fading-out');
      el.style.transition = 'opacity .4s ease, transform .4s ease';
      el.style.opacity = '0';
      el.style.transform = 'translateY(-6px)';
      setTimeout(function () { el.remove(); }, 420);
    }, 4200);
  });

  // Show selected filename next to custom file inputs
  document.querySelectorAll('input[type="file"]').forEach(function (input) {
    input.addEventListener('change', function () {
      var label = document.querySelector('[data-file-preview-for="' + input.id + '"]');
      if (label) {
        label.textContent = input.files.length ? input.files[0].name : '';
      }
    });
  });
});
