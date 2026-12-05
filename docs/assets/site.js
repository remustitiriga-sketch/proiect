/* Shared browser helpers. No network libraries and no raw HTML from Markdown. */
(() => {
  'use strict';
  // Change this only if publishing under a different owner or repository name.
  const fallbackRepository = 'https://github.com/etamade-com/uvt-cda-github-pentru-educatie';
  const match = location.hostname.match(/^([a-z0-9-]+)\.github\.io$/i);
  const parts = location.pathname.split('/').filter(Boolean);
  const detectedRepo = match && parts.length && !['prezentare','seminar','assets','index.html'].includes(parts[0])
    ? `https://github.com/${match[1]}/${encodeURIComponent(parts[0])}` : fallbackRepository;
  const configuredRepo = document.querySelector('meta[name="cda-repository"]')?.content;
  const repo = /^https:\/\/[^/]+\/[A-Za-z0-9_.-]+\/[A-Za-z0-9_.-]+$/.test(configuredRepo || '') ? configuredRepo : detectedRepo;
  const defaultBranch = document.querySelector('meta[name="cda-default-branch"]')?.content || 'main';
  const fallbackSite = fallbackRepository.replace('https://github.com/', 'https://').replace(/^(https:\/\/[^/]+)\//, '$1.github.io/');
  // The trusted Pages builder inserts these metadata only in PR previews.
  const previewRef = document.querySelector('meta[name="cda-preview-ref"]')?.content;
  const previewNumber = document.querySelector('meta[name="cda-preview-number"]')?.content;
  const preview = /^[a-f0-9]{40}$/.test(previewRef || '') && /^[1-9][0-9]*$/.test(previewNumber || '');
  const sourceRef = preview ? previewRef : encodeURIComponent(defaultBranch);
  function repoUrl(path) {
    // Previews point to an immutable PR revision, never to the production source.
    path = path.replace(/^\/(blob|tree|edit)\/main(?=\/|$)/, (_, kind) => '/' + (preview && kind === 'edit' ? 'blob' : kind) + '/' + sourceRef);
    return repo + path;
  }
  const offline = location.protocol === 'file:' || Boolean(window.CDA_OFFLINE);
  const el = (tag, cls, text) => {
    const node = document.createElement(tag);
    if (cls) node.className = cls;
    if (text !== undefined) node.textContent = text;
    return node;
  };
  async function loadMarkdown(file) {
    const response = await fetch(preview ? file.replace(/\.md$/, '.json') : file, {cache:'no-cache'});
    if (!response.ok) throw new Error('Sursa Markdown nu a putut fi încărcată.');
    return preview ? response.json() : response.text();
  }
  function safeUrl(raw) {
    const value = raw.trim();
    // Bibliography Markdown lives in 05-resurse/, not in the published docs/ tree.
    if (document.body?.dataset.repositorySource === '05-resurse/bibliografie.md' && !/^(?:[a-z][a-z0-9+.-]*:|#|\/)/i.test(value)) {
      try {
        const source = new URL(value, 'https://repository.invalid/05-resurse/bibliografie.md');
        if (source.origin === 'https://repository.invalid') return repoUrl('/blob/main' + source.pathname) + source.search + source.hash;
      } catch (_) { return null; }
    }
    if (/^\.\.\/\.\.\//.test(value)) return repoUrl('/blob/main/' + value.slice(6));
    if (offline && /^\.\.\/(seminar|bibliografie)\/?$/.test(value)) {
      const base = window.CDA_OFFLINE_SITE || fallbackSite;
      try { return new URL(value.slice(3), base.replace(/\/?$/, '/')).href; } catch (_) { return null; }
    }
    if (/^(https?:\/\/|mailto:|#|\.\.?\/)/i.test(value)) {
      try {
        const u = new URL(value, location.href);
        if (['http:','https:','mailto:','file:'].includes(u.protocol)) return value;
      } catch (_) {}
    }
    return null;
  }
  function inline(text, target) {
    // Small documented Markdown subset, with safe DOM construction instead of innerHTML.
    const pattern = /(`[^`\n]+`|!\[[^\]\n]*\]\([^\n)]+\)|\[[^\]\n]+\]\([^\n)]+\)|\*\*[^*\n]+\*\*|\*[^*\n]+\*|https?:\/\/[^\s<>]+)/g;
    let last = 0;
    for (const match of text.matchAll(pattern)) {
      target.append(document.createTextNode(text.slice(last, match.index)));
      const token = match[0];
      if (token.startsWith('`')) target.append(el('code','',token.slice(1,-1)));
      else if (token.startsWith('**')) { const n=el('strong'); inline(token.slice(2,-2),n); target.append(n); }
      else if (token.startsWith('*')) { const n=el('em'); inline(token.slice(1,-1),n); target.append(n); }
      else if (token.startsWith('![')) {
        const m=token.match(/^!\[([^\]]*)\]\(([^)]+)\)$/); const href=safeUrl(m[2]);
        if (href && !/^mailto:/.test(href)) { const img=el('img'); img.src=href; img.alt=m[1]; img.loading='lazy'; target.append(img); }
        else target.append(document.createTextNode(m[1]));
      } else {
        const m=token.match(/^\[([^\]]+)\]\(([^)]+)\)$/);
        const label=m?m[1]:token.replace(/[.,;:]$/, ''); const href=safeUrl(m?m[2]:label);
        const wantsQr=Boolean(m && /^QR:\s+/.test(label));
        const visibleLabel=wantsQr?label.replace(/^QR:\s+/,''):label;
        if (href) {
          const a=el('a'); a.href=href;
          if (wantsQr && window.CDA_QR) {
            const url=window.CDA_QR.resolveHref(href, location.href, offline ? (window.CDA_OFFLINE_SITE || fallbackSite) : null);
            if (url) {
              a.href=url;
              a.classList.add('qr-link');
              try { a.append(window.CDA_QR.graphic(document,url)); }
              catch (_) { /* Keep the same clickable link if the encoder fails. */ }
            }
          }
          a.append(document.createTextNode(visibleLabel));
          if (/^https?:/.test(href) || (wantsQr && /^https?:/.test(a.href))) { a.target='_blank'; a.rel='noopener noreferrer'; }
          target.append(a);
        } else target.append(document.createTextNode(visibleLabel));
        if (!m && label!==token) target.append(document.createTextNode(token.slice(label.length)));
      }
      last=match.index+token.length;
    }
    target.append(document.createTextNode(text.slice(last)));
    return target;
  }
  function inlinePlain(text,node) { node.textContent=text; }
  function blocks(markdown) {
    const lines=markdown.replace(/\r\n?/g,'\n').split('\n');
    const out=document.createDocumentFragment(); let i=0;
    const listPattern=/^\s*(?:[-*+]\s+|\d+\.\s+)/;
    const isTable=(j)=>lines[j]?.trim().startsWith('|') && /^\s*\|?\s*:?-{3,}/.test(lines[j+1]||'');
    const blockStart=(j)=>/^\s*(?:#{1,6}\s|```|>|<!--)/.test(lines[j]||'')||listPattern.test(lines[j]||'')||isTable(j);
    const cells=line=>line.trim().replace(/^\||\|$/g,'').split('|').map(v=>v.trim());
    while(i<lines.length) {
      const line=lines[i];
      if(!line.trim()){i++;continue;}
      if(/^\s*(?:---+|\*\*\*+)\s*$/.test(line)){out.append(el('hr'));i++;continue;}
      if(/^\s*<!--/.test(line)){while(i<lines.length&&!lines[i].includes('-->'))i++; i++; continue;}
      if(/^\s*```/.test(line)){
        const lang=line.trim().slice(3).trim(); const data=[]; i++;
        while(i<lines.length&&!/^\s*```/.test(lines[i]))data.push(lines[i++]); if(i<lines.length)i++;
        const pre=el('pre','code-block'); const code=el('code');
        if(lang==='diff'){ data.forEach((v,j)=>{ const row=el('span',v.startsWith('+')?'diff-add':v.startsWith('-')?'diff-remove':'',v); code.append(row); if(j<data.length-1)code.append('\n'); }); }
        else code.textContent=data.join('\n');
        if(lang)pre.dataset.language=lang; pre.append(code); out.append(pre); continue;
      }
      if(isTable(i)){
        const table=el('table'); const thead=el('thead'); const tr=el('tr');
        cells(lines[i]).forEach(v=>{const th=el('th');th.scope='col';inline(v,th);tr.append(th)});thead.append(tr);table.append(thead);i+=2;
        const tbody=el('tbody');while(i<lines.length&&lines[i].trim().startsWith('|')){const r=el('tr');cells(lines[i++]).forEach(v=>{const td=el('td');inline(v,td);r.append(td)});tbody.append(r)}table.append(tbody);const wrap=el('div','table-wrap');wrap.append(table);out.append(wrap);continue;
      }
      const heading=line.match(/^\s*(#{1,6})\s+(.+)/);
      if(heading){out.append(inline(heading[2],el(`h${heading[1].length}`)));i++;continue;}
      if(/^\s*>/.test(line)){const data=[];while(i<lines.length&&/^\s*>/.test(lines[i]))data.push(lines[i++].replace(/^\s*>\s?/,''));out.append(inline(data.join(' '),el('blockquote')));continue;}
      if(listPattern.test(line)){
        const ordered=/^\s*\d+\.\s/.test(line);const ul=el(ordered?'ol':'ul');
        while(i<lines.length&&listPattern.test(lines[i])&&ordered===/^\s*\d+\.\s/.test(lines[i])){
          const li=el('li');let txt=lines[i++].replace(listPattern,'');const task=txt.match(/^\[([ xX])\]\s+/);
          if(task){li.classList.add('task');const mark=el('span','task-box',task[1].toLowerCase()==='x'?'✓':'');mark.setAttribute('aria-hidden','true');li.append(mark);txt=txt.slice(task[0].length);}
          inline(txt,li);ul.append(li);
        }out.append(ul);continue;
      }
      const data=[line.trim()];i++;
      while(i<lines.length&&lines[i].trim()&&!blockStart(i)){data.push(lines[i++].trim());}
      out.append(inline(data.join(' '),el('p')));
    }return out;
  }
  function setupLinks(){document.querySelectorAll('[data-repo-path]').forEach(a=>{a.href=repoUrl(a.dataset.repoPath||'');a.target='_blank';a.rel='noopener noreferrer'});if(offline)document.querySelectorAll('[data-site-home]').forEach(a=>a.href=fallbackSite+'/');}
  window.CDA={repo, repoUrl, preview, loadMarkdown, fallbackSite, offline, el, inline, blocks, setupLinks};
})();
