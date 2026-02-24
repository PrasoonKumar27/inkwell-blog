// ---- LIKE BUTTON (AJAX) ----
const likeBtn = document.getElementById('like-btn');
if (likeBtn) {
  likeBtn.addEventListener('click', async () => {
    const postId = likeBtn.dataset.postId;
    const res = await fetch(`/post/${postId}/like`, { method: 'POST', headers: { 'X-CSRFToken': getCookie('csrf_token') } });
    const data = await res.json();
    const countEl = document.getElementById('like-count');
    countEl.innerHTML = `<i class="fas fa-heart"></i> ${data.count}`;
    if (data.liked) {
      likeBtn.classList.add('liked');
      likeBtn.querySelector('span').textContent = 'Unlike';
    } else {
      likeBtn.classList.remove('liked');
      likeBtn.querySelector('span').textContent = 'Like';
    }
  });
}

// ---- CSRF HELPER ----
function getCookie(name) {
  const cookies = document.cookie.split(';');
  for (let c of cookies) {
    const [k, v] = c.trim().split('=');
    if (k === name) return decodeURIComponent(v);
  }
  return '';
}

// ---- COVER IMAGE PREVIEW ----
const coverInput = document.getElementById('coverInput');
if (coverInput) {
  coverInput.addEventListener('change', function () {
    const file = this.files[0];
    if (!file) return;
    const reader = new FileReader();
    reader.onload = e => {
      const preview = document.getElementById('img-preview');
      preview.innerHTML = `<img src="${e.target.result}" alt="preview">`;
    };
    reader.readAsDataURL(file);
  });
}

// ---- AVATAR PREVIEW ----
const avatarInput = document.getElementById('avatarInput');
if (avatarInput) {
  avatarInput.addEventListener('change', function () {
    const file = this.files[0];
    if (!file) return;
    const reader = new FileReader();
    reader.onload = e => {
      document.getElementById('avatar-preview').src = e.target.result;
    };
    reader.readAsDataURL(file);
  });
}

// ---- AUTO-DISMISS FLASH MESSAGES ----
setTimeout(() => {
  document.querySelectorAll('.flash').forEach(el => el.remove());
}, 4500);
