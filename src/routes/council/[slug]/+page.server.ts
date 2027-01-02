import { error } from '@sveltejs/kit';
import { councils, practices, site } from '#lib/server/data.ts';

const TOP = 5;

export const entries = () => councils.map(({ slug }) => ({ slug }));

export function load({ params }) {
	const council = councils.find(({ slug }) => slug === params.slug);
	if (!council) error(404);

	const rows = council.practices
		.map((code) => practices[code])
		.filter(({ reason }) => reason !== 'hidden')
		.map(({ code, name, address, town, postcode, adults, adultsThen, change, sharedWith }) => {
			const moved = change === null ? 0 : adults! - adultsThen!;
			return {
        code,
        name,
        address,
        town,
        postcode,
        adults,
        change,
        moved,
        locations: sharedWith.length + 1
      };
		})
		.sort((one, other) => one.name.localeCompare(other.name, 'en-GB', { numeric: true }));
	const biggest = rows.toSorted((one, other) => other.moved - one.moved);

	return {
		name: council.name,
		slug: council.slug,
		latest: council.months.at(-1)!,
		rows,
		up: biggest.slice(0, TOP).filter(({ moved }) => moved > 0),
		down: biggest
			.reverse()
			.slice(0, TOP)
			.filter(({ moved }) => moved < 0),
		month: site.month,
		sixAgo: site.sixAgo
	};
}
