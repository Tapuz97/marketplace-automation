() => {
  const text = document.body?.innerText || '';
  const heading = [...document.querySelectorAll('h1,h2,[role="heading"]')]
    .map(e => e.textContent).join('\n');
  const blocked = /temporarily blocked|you're temporarily blocked|try again later|too many requests|unusual activity|חשבון.*נחסם|נסה שוב מאוחר יותר/i.test(heading + '\n' + text.slice(0, 1500));
  const login = !!document.querySelector('input[type="password"], iframe[src*="captcha"]') ||
    /\/login|\/checkpoint|\/challenge/.test(location.pathname);
  const search = document.querySelector('input[placeholder="Search your listings"],input[aria-label="Search your listings"],input[placeholder="חיפוש במודעות שלך"],input[aria-label="חיפוש במודעות שלך"]');
  const cards = [], nodes = new Map(), ambiguous_titles = [];
  for (const e of document.querySelectorAll('[role="button"]')) {
    const value = e.innerText || '';
    if (!/Listed on Marketplace|פורסם ב.Marketplace/i.test(value) || value.length > 1500) continue;
    const title = value.split('\n')[0].trim();
    if (!title) continue;
    if (nodes.has(title)) {
      const previous = nodes.get(title);
      if (!previous.contains(e) && !e.contains(previous)) ambiguous_titles.push(title);
      continue;
    }
    nodes.set(title, e);
    const status = value.match(/(?:^|\n)(Active|Sold|Out of Stock|Pending|פעיל|נמכר|אזל המלאי|בהמתנה)(?:\n|$)/i)?.[1] || 'unknown';
    cards.push({title, status, price_text: value.match(/₪[\d,]+(?:\.\d+)?/)?.[0] || null});
  }
  const links = [...document.querySelectorAll('a[href*="/marketplace/item/"]')]
    .filter(e => e.getClientRects().length)
    .map(e => e.href);
  return {url: location.href, blocked, login, seller_search: !!search,
    query: search?.value, cards, ambiguous_titles, item_links: links,
    listing_panel: /Your Listing|המודעה שלך/.test(heading),
    explicit_empty: /No listings found|No results found|You have no listings|לא נמצאו מודעות|לא נמצאו תוצאות/i.test(text)};
}
