/* Keep the actual page identity when Taxi replaces only the main content. */
(() => {
  const selector = 'meta[name="description"],meta[name="robots"],meta[property^="og:"],meta[name^="twitter:"],link[rel="canonical"],script[type="application/ld+json"]';
  window.SofianeSEO = {
    sync(page) {
      if (!page?.head) return;
      const replacements = [...page.head.querySelectorAll(selector)].map(node => node.cloneNode(true));
      document.head.querySelectorAll(selector).forEach(node => node.remove());
      document.head.append(...replacements);
    }
  };
})();
