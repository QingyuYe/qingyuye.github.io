/* Accessible tabs: click, Left/Right, Home/End; URL fragments preserve the selected panel. */
(() => {
  document.querySelectorAll('[data-tab-group]').forEach(group => {
    const list = group.querySelector('[role="tablist"]');
    const tabs = Array.from(list.querySelectorAll('[role="tab"]'));
    const panels = tabs.map(tab => document.getElementById(tab.dataset.tabTarget));
    if (!tabs.length || panels.some(panel => !panel)) return;
    const activate = (index, focus = false, updateUrl = false) => {
      tabs.forEach((tab, i) => { tab.setAttribute('aria-selected', String(i === index)); tab.tabIndex = i === index ? 0 : -1; panels[i].hidden = i !== index; });
      group.dataset.tabsReady = 'true';
      if (focus) tabs[index].focus();
      if (updateUrl) history.replaceState(null, '', '#' + panels[index].id);
    };
    tabs.forEach((tab, index) => {
      tab.addEventListener('click', () => activate(index, false, true));
      tab.addEventListener('keydown', event => {
        let next = index;
        if (event.key === 'ArrowRight') next = (index + 1) % tabs.length;
        else if (event.key === 'ArrowLeft') next = (index - 1 + tabs.length) % tabs.length;
        else if (event.key === 'Home') next = 0;
        else if (event.key === 'End') next = tabs.length - 1;
        else return;
        event.preventDefault(); activate(next, true, true);
      });
    });
    const fromHash = () => { const index = panels.findIndex(panel => '#' + panel.id === location.hash); if (index >= 0) activate(index); };
    const first = panels.findIndex(panel => '#' + panel.id === location.hash);
    activate(first >= 0 ? first : 0); window.addEventListener('hashchange', fromHash);
  });
})();
