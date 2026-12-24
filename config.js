/* ==========================================================================
   Daily Grace Verse (daily-verse-en) — Site settings
   --------------------------------------------------------------------------
   Edit this file only; changes apply on the next page load (no build step).

   1) siteUrl — absolute URL used for canonical / og:url.

   2) Overseas Christian printable slots — guide.slots
      (prayerPlanner / scriptureCards)
      - Both slots are OFF right now: enabled: false / url: ''.
        While off, the "For your quiet time" section shows quiet, non-clickable
        placeholder cards ("Coming soon") when showPlaceholder is true.
      - When a printable is ready, put its URL in `url` and set enabled: true
        to turn that card into a link card.
            url: 'https://...'
      - title / description / badge / priceLabel / ctaLabel are all editable.

   3) This is a Christian devotional tool. No saju, no AI quiz banners and no
      ad/affiliate slots are included — intentionally.
   ========================================================================== */

window.DAILY_GRACE_CONFIG = {
  siteName: 'Daily Grace Verse',
  siteTagline: 'A quiet verse, a card to keep, a journal for the soul',
  siteUrl: 'https://koreansumilim.github.io/daily-verse-en/',
  storagePrefix: 'dailygrace.en.v1',

  guide: {
    heading: 'For your quiet time',
    lead: 'Simple printables to keep Scripture close through the week.',
    slots: {
      prayerPlanner: {
        enabled: false,
        showPlaceholder: true,
        badge: 'Printable planner',
        title: 'Prayer & Gratitude Planner',
        description: 'A gentle weekly planner for prayers, gratitude, and answered-prayer notes — coming soon.',
        placeholderNote: 'Coming soon',
        priceLabel: '',
        ctaLabel: 'View planner',
        url: '',
        rel: 'noopener noreferrer'
      },
      scriptureCards: {
        enabled: false,
        showPlaceholder: true,
        badge: 'Printable cards',
        title: 'Scripture Memory Cards',
        description: 'Printable verse cards for your desk, mirror, or Bible cover — coming soon.',
        placeholderNote: 'Coming soon',
        priceLabel: '',
        ctaLabel: 'View cards',
        url: '',
        rel: 'noopener noreferrer'
      }
    }
  }
};
