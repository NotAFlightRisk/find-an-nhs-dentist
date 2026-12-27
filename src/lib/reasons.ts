import { month as monthName } from './format.ts';
import type { Reason } from './types.ts';

type Detail = { count?: number | null; month?: string | null };

/** Why a practice isn't ranked, short enough for a search result */
export const SHORT: Record<Reason, string> = {
  shared: 'Combined count for several locations',
  gone: 'Not in the latest monthly file',
  referral: 'May need a referral',
  urgent: 'Mostly urgent courses of treatment',
  contract: 'Contract paperwork may affect the count',
  moved: 'Contract location changed recently',
  small: 'Too few adults for a reliable percentage',
  elsewhere: 'Contract listed at another postcode',
  nopage: 'No NHS page to link to',
  hidden: 'Figures temporarily hidden'
};

/** The same, in full for the practice's own page */
export const FULL: Record<Reason, (detail: Detail) => string> = {
  shared: ({ count }) =>
    `NHSBSA gives one combined count for ${count} locations, so this practice isn't ranked.`,
  gone: ({ month }) =>
    `This practice was last in the monthly file in ${monthName(month!)}. Not appearing in the file doesn't mean it has closed.`,
  referral: () =>
    "It's run by an NHS trust or community dental service, which often need a referral.",
  urgent: () =>
    'More than half of its courses of treatment were urgent ones, so it may be mostly an urgent care service.',
  contract: () =>
    "A contract with 400 or more adults started or stopped appearing in the monthly file. That paperwork could make the count look like it changed for reasons we can't identify.",
  moved: () =>
    "A contract's practice code or postcode has changed recently, so its count may belong to another address.",
  small: () =>
    'There were fewer than 400 adults at one end of the six-month comparison, so a few people would have too much effect on the percentage.',
  elsewhere: () =>
    "NHSBSA's file has this practice's contract at a different postcode, so we haven't used its count for ranking.",
  nopage: () =>
    "There isn't a page for this practice on the NHS website, so there's no number to link to.",
  hidden: () => "We've hidden these figures while something is checked."
};
