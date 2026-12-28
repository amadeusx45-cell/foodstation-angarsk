const $ = id => document.getElementById(id);
const demoMode = window.FOODSTATION_DEMO === true;
const money = n => new Intl.NumberFormat('ru-RU').format(n) + ' ₽';
const cartKey = 'foodstation-cart-v1';
let menu = [], current = 0, cart = {};
try { cart = JSON.parse(localStorage.getItem(cartKey) || '{}') || {}; } catch { cart = {}; }
let cartSauces = {};
try { cartSauces = JSON.parse(localStorage.getItem(cartKey + '-sauces') || '{}') || {}; } catch {}
const el = (tag, cls, text) => {
  const node = document.createElement(tag);
  if (cls) node.className = cls;
  if (text !== undefined) node.textContent = text;
  return node;
};
const variantItem = (item, variant) => variant ? {
  ...item, id:variant.id, name:item.name + ' · ' + variant.label,
  price:variant.price, portion:variant.weight, weight:variant.weight
} : item;
const allItems = () => menu.flatMap(group => group.items.flatMap(item =>
  item.variants?.length ? item.variants.map(v => variantItem(item, v)) : [item]
));
const itemById = id => allItems().find(item => item.id === Number(id));
const save = () => { try {
  localStorage.setItem(cartKey, JSON.stringify(cart));
  localStorage.setItem(cartKey + '-sauces', JSON.stringify(cartSauces));
} catch {} };
const imagePath = name => './assets/food/' + name + '.jpg';
function renderCategories() {
  $('categories').replaceChildren();
  menu.forEach((group, index) => {
    const b = el('button', '', group.name);
    b.type = 'button';
    b.setAttribute('aria-pressed', String(index === current));
    b.addEventListener('click', () => {
      current = index;
      renderCategories();
      renderProducts();
      $('categories').children[index].focus({preventScroll:true});
    });
    $('categories').append(b);
  });
}
function renderProducts() {
  const root = $('products');
  root.replaceChildren();
  menu[current].items.forEach(item => {
    const card = el('article', 'product');
    let selected = item.variants?.length ? item.variants[0] : null;
    if (item.image) {
      const photo = el('div', 'product-image');
      const img = el('img');
      img.src = imagePath(item.image);
      img.alt = 'Иллюстрация к позиции «' + item.name + '»';
      img.loading = 'lazy';
        photo.append(img);
        if (!item.image.startsWith('dish-')) photo.append(el('small', 'illustration-label', 'Иллюстрация'));
        card.append(photo);
    } else {
      const placeholder = el('div', 'product-image photo-placeholder');
      placeholder.append(el('span', '', '✦'), el('small', '', 'Фото появится позже'));
      card.append(placeholder);
    }
    const body = el('div', 'product-body');
    body.append(el('h3', '', item.name));
    const portion = el('p', 'portion', selected?.weight || item.weight || item.portion || '');
    if (!portion.textContent) portion.hidden = true;
    body.append(portion);
    if (item.description) body.append(el('p', 'description', item.description));
    const bottom = el('div', 'product-bottom');
    const price = el('span', 'price', item.price === null ? 'Уточнить' : money(item.price));
    bottom.append(price);
    if (item.variants?.length) {
      const label = el('label', 'variant-label', 'Размер / порция');
      const select = el('select', 'variant-select');
      item.variants.forEach(v => {
        const option = el('option', '', v.label);
        option.value = v.id; select.append(option);
      });
      select.onchange = () => {
        selected = item.variants.find(v => v.id === Number(select.value));
        price.textContent = money(selected.price);
        portion.textContent = selected.weight;
        portion.hidden = !selected.weight;
      };
      label.append(select); body.append(label);
    }
    const add = el('button', 'primary raised add', 'Добавить в корзину');
    add.type = 'button';
    add.disabled = item.price === null || item.availability === false;
    add.addEventListener('click', () => {
      const id = selected?.id || item.id;
      cart[id] = Math.min(99, (Number(cart[id]) || 0) + 1);
      save(); renderCart();
      add.textContent = 'Добавлено ✓';
      $('open-cart').animate([{transform:'scale(1)'},{transform:'scale(1.09)'},{transform:'scale(1)'}], {duration:280});
      clearTimeout(add.feedbackTimer);
      add.feedbackTimer = setTimeout(() => { add.textContent = 'Добавить в корзину'; }, 1100);
    });
    bottom.append(add); body.append(bottom); card.append(body); root.append(card);
  });
}
function changeQty(id, delta) {
  const qty = (Number(cart[id]) || 0) + delta;
  if (qty <= 0) { delete cart[id]; delete cartSauces[id]; } else cart[id] = Math.min(99, qty);
  save(); renderCart();
}
function renderCart() {
  const root = $('cart-items'); root.replaceChildren();
  let total = 0, count = 0;
  Object.entries(cart).forEach(([id, raw]) => {
    const item = itemById(id), qty = Number(raw);
    if (!item || item.price === null || !Number.isInteger(qty) || qty < 1 || qty > 99) { delete cart[id]; return; }
    total += item.price * qty; count += qty;
    const row = el('div', 'cart-row'), info = el('div');
    info.append(el('strong', '', item.name), el('p', 'portion', money(item.price * qty)));
    if (item.variants?.length) {
      const select = el('select', 'cart-variant');
      select.setAttribute('aria-label', 'Изменить порцию: ' + item.name);
      item.variants.forEach(v => {
        const option = el('option', '', v.label);
        option.value = v.id; option.selected = v.id === item.id; select.append(option);
      });
      select.onchange = () => {
        const next = Number(select.value);
        if (next === item.id) return;
        delete cart[item.id];
        cart[next] = Math.min(99, (Number(cart[next]) || 0) + qty);
        if (cartSauces[item.id]) { cartSauces[next] = cartSauces[item.id]; delete cartSauces[item.id]; }
        save(); renderCart();
      };
      info.append(select);
    }
    if (item.category === 'Наборы' || item.id >= 39 && item.id <= 41) {
      const select = el('select', 'cart-variant');
      select.setAttribute('aria-label', 'Бесплатный соус: ' + item.name);
      const none = el('option', '', 'Соус не выбран'); none.value = ''; select.append(none);
      const sauces = menu.find(g => g.name === 'Соусы')?.items || [];
      sauces.forEach(s => {
        const opt = el('option', '', s.name);
        opt.value = s.name; opt.selected = cartSauces[id] === s.name; select.append(opt);
      });
      select.onchange = () => { cartSauces[id] = select.value; save(); };
      info.append(select);
    }
    const controls = el('div', 'quantity');
    const minus = el('button', '', '−'), plus = el('button', '', '+');
    minus.type = plus.type = 'button';
    minus.setAttribute('aria-label', 'Уменьшить количество: ' + item.name);
    plus.setAttribute('aria-label', 'Увеличить количество: ' + item.name);
    minus.onclick = () => changeQty(id, -1); plus.onclick = () => changeQty(id, 1);
    controls.append(minus, el('span', '', String(qty)), plus); row.append(info, controls); root.append(row);
  });
  if (!count) {
    root.append(el('p', 'muted', 'Корзина пока пуста.'));
    const choose = el('a', 'secondary raised', 'Выбрать блюда');
    choose.href = '#menu';
    choose.onclick = () => $('cart-dialog').close();
    root.append(choose);
  }
  $('cart-count').textContent = count;
  $('total').textContent = money(total);
  $('clear-cart').disabled = $('submit-order').disabled = !count;
}
function openCart() { renderCart(); $('cart-dialog').showModal(); }
$('open-cart').onclick = openCart;
$('close-cart').onclick = () => $('cart-dialog').close();
$('hero-order').onclick = openCart;
$('clear-cart').onclick = () => { cart = {}; cartSauces = {}; save(); renderCart(); $('order-status').textContent = ''; };
$('order-form').elements.method.onchange = event => {
  const delivery = event.target.value === 'delivery';
  $('address-label').hidden = !delivery;
  $('order-form').elements.address.required = delivery;
};
async function post(url, data) {
  const response = await fetch(url, {method:'POST', headers:{'Content-Type':'application/json'}, body:JSON.stringify(data)});
  const result = await response.json();
  if (!response.ok) throw new Error(result.error || 'Не удалось отправить данные.');
  return result;
}
$('order-form').onsubmit = async event => {
  event.preventDefault();
  if (!Object.keys(cart).length) return;
  const form = event.currentTarget, status = $('order-status');
  const data = Object.fromEntries(new FormData(form));
  data.items = Object.entries(cart).map(([id, qty]) => ({id:Number(id), qty:Number(qty), sauce:cartSauces[id] || ''}));
  $('submit-order').disabled = true; status.textContent = 'Отправляем…';
  try {
    const result = await post('/api/orders', data);
    status.textContent = 'Заказ № ' + result.id + ' сохранён. Для подтверждения свяжитесь с заведением по телефону +7 914 916 60 11.';
    cart = {}; cartSauces = {}; save(); form.reset(); $('address-label').hidden = true; form.elements.address.required = false;
  } catch (error) { status.textContent = 'Заказ не отправлен. ' + (error.message || 'Попробуйте ещё раз.'); }
  finally { renderCart(); }
};
function displayReviews(reviews) {
  const root = $('review-list'); root.replaceChildren();
  if (!reviews.length) root.append(el('p', 'muted', 'Пока нет отзывов. Поделитесь первым впечатлением.'));
  reviews.forEach(r => {
    const card = el('article', 'review');
    card.append(el('strong', '', r.name), el('p', 'gold', '★'.repeat(r.rating) + '☆'.repeat(5-r.rating)), el('p', '', r.text));
    root.append(card);
  });
}
$('review-form').onsubmit = async event => {
  event.preventDefault();
  const form = event.currentTarget, button = form.querySelector('button'), status = $('review-status');
  button.disabled = true;
  try {
    await post('/api/reviews', Object.fromEntries(new FormData(form)));
    form.reset(); status.textContent = 'Спасибо! Отзыв опубликован.';
    await loadReviews();
  } catch (error) { status.textContent = 'Не удалось опубликовать отзыв. ' + error.message; }
  finally { button.disabled = false; }
};
async function loadReviews() {
    if (demoMode) {
      $('review-list').textContent = 'Отзывы доступны на основном сайте.';
      return;
    }
  const response = await fetch('/api/reviews');
  if (!response.ok) throw new Error('Ошибка загрузки отзывов.');
  displayReviews(await response.json());
}
const gallery = [
  'Гамбургер с соусом', 'Картофель фри', 'Хот-дог', 'Картофельные дольки',
  'Корзинки с картофелем', 'Бургер с беконом', 'Бургер с сыром',
  'Бургер с кунжутом', 'Котлета с яйцом', 'Лапша WOK',
  'Салат с сухариками', 'Суп', 'Крем-суп', 'Десерт',
  'Салат с курицей', 'Напитки', 'Блюдо с овощами', 'Салат с мясом',
  'Фудстанция вечером', 'Фудстанция', 'Район Фудстанции'
].map((caption, i) => {
  const suffix = [0,5,6,7].includes(i) ? '-bright' : '';
  return ['./assets/food/gallery-photo-' + String(i + 1).padStart(2, '0') + suffix + '.png', caption];
});
gallery.forEach(([src, caption]) => {
  const button = el('button', 'gallery-item'), img = el('img');
  button.type = 'button'; img.src = src; img.alt = caption; img.loading = 'lazy';
  button.append(img, el('span', '', caption));
  button.onclick = () => {
    $('lightbox-img').src = src; $('lightbox-img').alt = caption;
    $('lightbox-caption').textContent = caption; $('lightbox').showModal();
  };
  $('gallery-grid').append(button);
});
$('close-lightbox').onclick = () => $('lightbox').close();
for (const id of ['cart-dialog','lightbox','credits-dialog']) {
  const dialog = $(id);
  dialog.addEventListener('click', event => { if (event.target === dialog) dialog.close(); });
}
$('close-credits').onclick = () => $('credits-dialog').close();
$('open-credits').onclick = async () => {
  const root = $('credits-list');
  root.textContent = 'Загрузка…';
  $('credits-dialog').showModal();
  try {
    const response = await fetch('./assets/credits.json');
    const credits = await response.json();
    root.replaceChildren();
    Object.values(credits).forEach(c => {
      const row = el('p', 'credit-row');
      const source = el('a', '', c.title);
      source.href = c.source; source.target = '_blank'; source.rel = 'noopener';
      row.append(source, document.createTextNode(' · ' + (c.author || 'Автор указан на странице файла') + ' · '));
      if (c.license && c.license.startsWith('http')) {
        const license = el('a', '', 'Лицензия');
        license.href = c.license; license.target = '_blank'; license.rel = 'noopener'; row.append(license);
      } else row.append(document.createTextNode(c.license || 'См. источник'));
      root.append(row);
    });
  } catch { root.textContent = 'Не удалось загрузить сведения об источниках.'; }
};
async function init() {
    if (demoMode) {
      $('order-form').hidden = true;
      $('review-form').hidden = true;
      const notice = el('p', 'muted', 'Демонстрационная версия. Для заказа позвоните по номеру +7 914 916 60 11.');
      $('order-form').before(notice);
    }
  try {
    const response = await fetch('./menu.json?v=20261228-7', {cache:'no-store'});
    if (!response.ok) throw new Error();
    menu = await response.json(); renderCategories(); renderProducts(); renderCart();
  } catch { $('products').textContent = 'Меню недоступно. Запустите сайт через сервер и обновите страницу.'; }
  loadReviews().catch(() => { $('review-list').textContent = 'Отзывы временно недоступны.'; });
}
init();
if ('IntersectionObserver' in window && !matchMedia('(prefers-reduced-motion: reduce)').matches) {
  const reveal = new IntersectionObserver(entries => {
    entries.forEach(entry => {
      if (entry.isIntersecting) {
        entry.target.classList.add('section-enter');
        reveal.unobserve(entry.target);
      }
    });
  }, {threshold:0.08});
  document.querySelectorAll('.section').forEach(section => reveal.observe(section));
}

