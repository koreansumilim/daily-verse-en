/* ==========================================================================
   Daily Grace Verse (daily-verse-en) — Site settings
   --------------------------------------------------------------------------
   Edit this file only; changes apply on the next page load (no build step).

   1) siteUrl — absolute URL used for canonical / og:url.

   2) Overseas Christian printable slots — guide.slots
      (prayerPlanner / scriptureCards)
      - prayerPlanner is ON: KJI Studio's "Pastel Minimal Christian Printable Pack 2027"
        ($4.90 · Gumroad) — https://standby76.gumroad.com/l/pastel-minimal-christian-printable-pack-2027
      - scriptureCards is hidden (enabled: false, showPlaceholder: false).
      - To turn a slot into a link card, put its URL in `url` and set enabled: true.
        While off, showPlaceholder: true shows a quiet, non-clickable "Coming soon" card.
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
        enabled: true,
        showPlaceholder: false,
        badge: 'Printable pack',
        title: 'Pastel Minimal Christian Printable Pack 2027',
        description: '30-day prayer & gratitude planner (Letter/A4), 12 scripture cards, and 6 phone wallpapers (KJV & WEB).',
        placeholderNote: '',
        priceLabel: '$4.90',
        ctaLabel: 'View on Gumroad',
        url: 'https://standby76.gumroad.com/l/pastel-minimal-christian-printable-pack-2027',
        rel: 'noopener noreferrer'
      },
      scriptureCards: {
        enabled: false,
        showPlaceholder: false,
        badge: 'Printable cards',
        title: 'Scripture Memory Cards',
        description: 'Printable verse cards for your desk, mirror, or Bible cover — coming soon.',
        placeholderNote: '',
        priceLabel: '',
        ctaLabel: 'View cards',
        url: '',
        rel: 'noopener noreferrer'
      }
    }
  }
};
