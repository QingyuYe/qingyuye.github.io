/* 搜索仅过滤当前模块；原生details保持键盘可操作。资源文本使用textContent。 */
(() => {
  const reveal = () => { const target = document.getElementById(decodeURIComponent(location.hash.slice(1))); if (target?.tagName === 'DETAILS') { target.open = true; target.hidden = false; } };
  window.addEventListener('hashchange', reveal); reveal();
  document.querySelectorAll('[data-function-search]').forEach(input => input.addEventListener('input', () => { const q = input.value.trim().toLowerCase(); document.querySelectorAll('[data-function-item]').forEach(item => item.hidden = !item.dataset.functionItem.includes(q)); document.querySelectorAll('[data-function-row]').forEach(item => item.hidden = !item.dataset.functionRow.includes(q)); }));
  document.querySelectorAll('[data-resource-preview]').forEach(button => button.addEventListener('click', async () => {
    const box = document.getElementById('resource-preview'); box.hidden = false; box.textContent = '正在读取…';
    try { const response = await fetch(button.dataset.resourcePreview); if (!response.ok) throw Error(response.status); const size = Number(response.headers.get('content-length')); if (size > 1048576) { box.textContent = '文件超过1 MB，请下载后查看。'; return; } const reader = response.body.getReader(); const chunks = []; let total = 0; while (true) { const part = await reader.read(); if (part.done) break; total += part.value.length; if (total > 1048576) { await reader.cancel(); box.textContent = '文件超过1 MB，请下载后查看。'; return; } chunks.push(part.value); } const bytes = new Uint8Array(total); let offset = 0; chunks.forEach(chunk => {bytes.set(chunk, offset); offset += chunk.length;}); box.textContent = new TextDecoder().decode(bytes); box.scrollIntoView({block:'nearest'}); }
    catch (error) { box.textContent = '预览读取失败，请使用下载链接。'; }
  }));
})();
