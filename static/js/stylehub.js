/* ==========================================================================
   STYLEHUB — Interactive Storefront Engine
   ========================================================================== */

function getCookie(name) {
  let cookieValue = null;
  if (document.cookie && document.cookie !== '') {
    const cookies = document.cookie.split(';');
    for (let i = 0; i < cookies.length; i++) {
      const cookie = cookies[i].trim();
      if (cookie.substring(0, name.length + 1) === (name + '=')) {
        cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
        break;
      }
    }
  }
  return cookieValue;
}

const CSRF_TOKEN = getCookie('csrftoken');

function formatINR(num) {
  return '₹' + Number(num || 0).toLocaleString('en-IN', { maximumFractionDigits: 0 });
}

function showToast(message) {
  const container = document.getElementById('shToastContainer');
  if (!container) return;
  const toast = document.createElement('div');
  toast.className = 'sh-toast';
  toast.textContent = message;
  container.appendChild(toast);
  setTimeout(() => {
    toast.style.opacity = '0';
    toast.style.transform = 'translateY(10px)';
    toast.style.transition = 'all 0.3s ease';
    setTimeout(() => toast.remove(), 300);
  }, 3200);
}

// Backdrop & Drawer Helpers
const backdrop = document.getElementById('shBackdrop');

function closeAllOverlays() {
  document.querySelectorAll('.sh-drawer, .sh-search-overlay').forEach(el => el.classList.remove('open'));
  if (backdrop) backdrop.classList.remove('open');
  document.body.style.overflow = '';
}

function openCartDrawer() {
  closeAllOverlays();
  const drawer = document.getElementById('shCartDrawer');
  if (drawer) {
    drawer.classList.add('open');
    backdrop?.classList.add('open');
    document.body.style.overflow = 'hidden';
    fetchCartState();
  }
}

function openMobileMenu() {
  closeAllOverlays();
  const drawer = document.getElementById('shMobileDrawer');
  if (drawer) {
    drawer.classList.add('open');
    backdrop?.classList.add('open');
    document.body.style.overflow = 'hidden';
  }
}

function openSearchOverlay() {
  closeAllOverlays();
  const overlay = document.getElementById('shSearchOverlay');
  if (overlay) {
    overlay.classList.add('open');
    backdrop?.classList.add('open');
    document.getElementById('shSearchInput')?.focus();
  }
}

backdrop?.addEventListener('click', closeAllOverlays);

// Sticky Navbar Scroll Effect
window.addEventListener('scroll', () => {
  const nav = document.getElementById('shNavbar');
  if (nav) {
    nav.classList.toggle('scrolled', window.scrollY > 30);
  }
});

// Cart Rendering & AJAX
function renderCartDrawer(data) {
  const body = document.getElementById('shCartDrawerBody');
  const subtotalEl = document.getElementById('shCartDrawerSubtotal');
  const counts = document.querySelectorAll('.js-cart-count');
  counts.forEach(el => { el.textContent = data.count || 0; });
  if (subtotalEl) subtotalEl.textContent = formatINR(data.subtotal);
  if (!body) return;

  if (!data.items || data.items.length === 0) {
    body.innerHTML = `
      <div class="text-center py-5 px-3">
        <p class="sh-eyebrow mb-2">Your Bag</p>
        <h4 class="font-serif mb-3">Your bag is currently empty</h4>
        <p class="text-secondary small mb-4">Explore our curated new arrivals and timeless editorial essentials.</p>
        <a href="/shop/" class="btn-sh-primary w-100">Explore Collection</a>
      </div>
    `;
    return;
  }

  body.innerHTML = data.items.map(item => `
    <div class="d-flex gap-3 py-3 border-bottom" style="border-color: rgba(17,17,17,0.08)!important;">
      <img src="${item.image_url}" alt="${item.name}" style="width:76px;height:102px;object-fit:cover;background:#E9E2D5;">
      <div class="flex-grow-1">
        <div class="d-flex justify-content-between align-items-start gap-2">
          <a href="/product/${item.slug}/" class="fw-medium small text-dark">${item.name}</a>
          <button type="button" class="btn-close" style="font-size:0.65rem;" onclick="removeCartItem('${item.key}')" aria-label="Remove"></button>
        </div>
        <div class="text-secondary" style="font-size:0.75rem;">Size: ${item.size}</div>
        <div class="d-flex justify-content-between align-items-center mt-2">
          <div class="d-inline-flex align-items-center border" style="border-color:rgba(17,17,17,0.15)!important;">
            <button type="button" class="btn btn-sm py-0 px-2 border-0" onclick="updateCartItem('${item.key}', ${item.quantity - 1})">−</button>
            <span class="px-2 small">${item.quantity}</span>
            <button type="button" class="btn btn-sm py-0 px-2 border-0" onclick="updateCartItem('${item.key}', ${item.quantity + 1})">+</button>
          </div>
          <span class="small fw-medium">${formatINR(item.line_total)}</span>
        </div>
      </div>
    </div>
  `).join('');
}

async function fetchCartState() {
  const res = await fetch('/orders/api/cart/');
  const data = await res.json();
  renderCartDrawer(data);
}

async function addToCart(productId, size = 'M', color = '#111111', quantity = 1) {
  const form = new FormData();
  form.append('size', size);
  form.append('color', color);
  form.append('quantity', quantity);
  const res = await fetch(`/orders/api/cart/add/${productId}/`, {
    method: 'POST',
    headers: { 'X-CSRFToken': CSRF_TOKEN },
    body: form,
  });
  const data = await res.json();
  if (data.ok) {
    renderCartDrawer(data);
    showToast(data.message);
    openCartDrawer();
  }
}

async function updateCartItem(key, qty) {
  const form = new FormData();
  form.append('key', key);
  form.append('quantity', qty);
  const res = await fetch('/orders/api/cart/update/', {
    method: 'POST',
    headers: { 'X-CSRFToken': CSRF_TOKEN },
    body: form,
  });
  const data = await res.json();
  if (data.ok) {
    renderCartDrawer(data);
    if (document.body.dataset.page === 'cart') window.location.reload();
  }
}

async function removeCartItem(key) {
  const form = new FormData();
  form.append('key', key);
  const res = await fetch('/orders/api/cart/remove/', {
    method: 'POST',
    headers: { 'X-CSRFToken': CSRF_TOKEN },
    body: form,
  });
  const data = await res.json();
  if (data.ok) {
    renderCartDrawer(data);
    showToast('Item removed from your bag.');
    if (document.body.dataset.page === 'cart') window.location.reload();
  }
}

// Wishlist Toggle
async function toggleWishlist(productId, btn) {
  const res = await fetch(`/api/wishlist/toggle/${productId}/`, {
    method: 'POST',
    headers: { 'X-CSRFToken': CSRF_TOKEN },
  });
  const data = await res.json();
  document.querySelectorAll('.js-wishlist-count').forEach(el => { el.textContent = data.count; });
  if (btn) btn.classList.toggle('active', data.added);
  showToast(data.message);
}

// Quick View Modal
async function openQuickView(productId) {
  const res = await fetch(`/api/quick-view/${productId}/`);
  const p = await res.json();
  document.getElementById('qvImage').src = p.image_url;
  document.getElementById('qvEyebrow').textContent = `${p.collection} · ${p.category}`;
  document.getElementById('qvTitle').textContent = p.name;
  document.getElementById('qvPrice').textContent = formatINR(p.price);
  document.getElementById('qvDesc').textContent = p.description;
  document.getElementById('qvLink').href = p.url;

  const sizesWrap = document.getElementById('qvSizes');
  let selectedSize = p.sizes[0] || 'M';
  sizesWrap.innerHTML = p.sizes.map((s, i) =>
    `<button type="button" class="sh-size-pill ${i === 0 ? 'active' : ''}" data-size="${s}">${s}</button>`
  ).join('');
  sizesWrap.querySelectorAll('button').forEach(b => {
    b.addEventListener('click', () => {
      sizesWrap.querySelectorAll('button').forEach(x => x.classList.remove('active'));
      b.classList.add('active');
      selectedSize = b.dataset.size;
    });
  });

  const addBtn = document.getElementById('qvAddBtn');
  addBtn.onclick = () => {
    const modal = bootstrap.Modal.getInstance(document.getElementById('shQuickViewModal'));
    modal?.hide();
    addToCart(p.id, selectedSize, p.colors[0] || '#111111', 1);
  };

  const modal = new bootstrap.Modal(document.getElementById('shQuickViewModal'));
  modal.show();
}

// Live Search Suggestions
let searchTimer = null;
const searchInput = document.getElementById('shSearchInput');
const searchResults = document.getElementById('shSearchResults');

searchInput?.addEventListener('input', (e) => {
  clearTimeout(searchTimer);
  const q = e.target.value.trim();
  if (q.length < 2) {
    if (searchResults) searchResults.innerHTML = '';
    return;
  }
  searchTimer = setTimeout(async () => {
    const res = await fetch(`/api/search/?q=${encodeURIComponent(q)}`);
    const data = await res.json();
    if (!searchResults) return;
    if (!data.results.length) {
      searchResults.innerHTML = `<p class="text-secondary small mt-3">No pieces found for "${q}".</p>`;
      return;
    }
    searchResults.innerHTML = `
      <div class="row g-3 mt-2">
        ${data.results.map(item => `
          <div class="col-6 col-md-4 col-lg-2">
            <a href="${item.url}" class="d-block">
              <img src="${item.image_url}" alt="${item.name}" style="width:100%;aspect-ratio:3/4;object-fit:cover;background:#E9E2D5;">
              <div class="small fw-medium mt-2 text-truncate">${item.name}</div>
              <div class="small text-secondary">₹${item.price}</div>
            </a>
          </div>
        `).join('')}
      </div>
    `;
  }, 220);
});

// Newsletter AJAX
document.querySelectorAll('.js-newsletter-form').forEach(form => {
  form.addEventListener('submit', async (e) => {
    e.preventDefault();
    const formData = new FormData(form);
    const res = await fetch('/api/newsletter/', {
      method: 'POST',
      headers: { 'X-CSRFToken': CSRF_TOKEN },
      body: formData,
    });
    const data = await res.json();
    showToast(data.message);
    if (data.ok) form.reset();
  });
});

// Image Hover Zoom on Product Detail Page
document.querySelectorAll('.sh-zoom-wrap').forEach(wrap => {
  const img = wrap.querySelector('img');
  if (!img) return;
  wrap.addEventListener('mousemove', (e) => {
    const rect = wrap.getBoundingClientRect();
    const x = ((e.clientX - rect.left) / rect.width) * 100;
    const y = ((e.clientY - rect.top) / rect.height) * 100;
    img.style.transformOrigin = `${x}% ${y}%`;
    img.style.transform = 'scale(1.65)';
  });
  wrap.addEventListener('mouseleave', () => {
    img.style.transform = 'scale(1)';
  });
});

// Initialize AOS
document.addEventListener('DOMContentLoaded', () => {
  if (typeof AOS !== 'undefined') {
    AOS.init({ duration: 750, once: true, offset: 60 });
  }
});
