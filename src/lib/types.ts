export type Reason =
  | 'shared'
  | 'gone'
  | 'referral'
  | 'urgent'
  | 'contract'
  | 'moved'
  | 'small'
  | 'elsewhere'
  | 'nopage'
  | 'hidden';

export type Under2s = { count: number; hidden: boolean };

export type Practice = {
  code: string;
  name: string;
  address: string;
  town: string;
  postcode: string;
  reason: Reason | null;
  council: { name: string; slug: string } | null;
  page: string | null;
  adults: number | null;
  children: number | null;
  adultsThen: number | null;
  change: number | null;
  adultsBy: (number | null)[];
  childrenBy: (number | null)[];
  lastSeen: string | null;
  under2s: Under2s | null;
  work: number | null;
  sharedWith: string[];
};

export type CouncilMonth = {
  month: string;
  practices: number;
  rose: number;
  fell: number;
  up: number;
  down: number;
  left: number;
};

export type Council = {
  name: string;
  slug: string;
  practices: string[];
  months: CouncilMonth[];
};

export type Site = {
  month: string;
  sixAgo: string;
  since: string;
  april: string;
  released: string;
  practices: number;
  ranked: number;
  backtest: { top: number; nearest: number; first: string; last: string; searches: number };
  ringFirst: boolean;
  csvBytes: number;
  checks: {
    parts: { practices: number; combined: number; unplaced: number };
    total: number;
    official: {
      month: string;
      within: number;
      councils: number;
      lower: number;
      adults: [ours: number, theirs: number];
      children: [ours: number, theirs: number];
    };
    reissues: { month: string; noticed: string; moved: string }[];
  };
};
