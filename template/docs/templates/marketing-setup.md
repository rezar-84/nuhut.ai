---
status: draft
owner: cro-analyst
last-reviewed: YYYY-MM-DD
---

# Marketing setup — {{PROJECT_NAME}}

> How measurement is set up, proof that it works, and whether the site is ready for paid
> traffic. *What* is measured lives in `measurement-plan.md`. The `launch_check.py` script
> in the `sdlc-marketing-setup` skill reads this file, so keep the headings, the table
> columns and the checklist items. Write dates as YYYY-MM-DD and money as plain numbers
> (`1500` or `1500.00`). Never record a password, key or token here.

## Basics

| Field | Value |
| --- | --- |
| Runs ads | _(yes or no)_ |
| Reason for a single analytics system | _(leave blank when there are two)_ |
| Regulated sector | _(no, or which one and who approves claims)_ |
| Official phone number | |

A site that runs ads uses two independent analytics systems by default. When both drop, look
at behaviour or a shared cause. When one drops, look at tracking.

## Accounts

The client owns the accounts. If the agency runs one, name how the client gets the data out.

| Account | Owner | Billed to | Agency access | Recovery contact (a role, not a name) | Data on exit |
| --- | --- | --- | --- | --- | --- |
| Analytics | | | | | |
| Tag manager | | | | | |
| Ads | | | | | |
| Search tools, business profile | | | | | |

Ad account currency and time zone: _(the client's market; often impossible to change later)_

## Tags and data flow

- Container or property ID per environment: _(no ID means nothing loads; development never
  reports into production)_
- What loads the analytics script: _(one route only, or page views count twice)_
- Automatic collection of emails or other user data: _(off, unless approved in writing)_
- Proxy in front of analytics, if any: _(where it logs an event the server did not store,
  and how long those logs are kept)_

## Consent

The project's privacy decision governs, per region: _(link it)_. A cookieless tool is not
automatically exempt. See `../roles/privacy-legal.md`.

| Case | Phone | Desktop | Date |
| --- | --- | --- | --- |
| No choice made | | | |
| Accepted | | | |
| Declined | | | |
| Global Privacy Control on | | | |

## Events

- Primary conversions: _(real actions only: a call, a booking, a form sent; never a page view)_
- Secondary events: _(…)_
- Names and payload: `measurement-plan.md` → Event conventions.

## Campaign naming and links

- Pattern: _(for example `BRAND / TYPE / SERVICE / AREA / LANGUAGE`)_
- UTM values are labels we set. A visitor's search term never goes into the URL of a health,
  legal, financial or other sensitive service.
- The source is kept for the whole visit: _(how)_

## Landing pages

| Service | Page | First phone screen shows service, place and action | Phone links match the official number | Claims confirmed by, on |
| --- | --- | --- | --- | --- |
| | | | | |

## Arrival test

Intercepting requests in a browser shows that events are sent. This test shows that they
arrive. On a real device that is not excluded as internal traffic, accept analytics, wait
for the page to settle, then do each primary action. Do at least 10 actions in all, then
find your own events in every system. Repeat before launch, before ads start, and after any
release that touches tags, consent, links or the proxy.

| Field | Value |
| --- | --- |
| Date | |
| Method | _(`real device`; an intercepted or simulated request does not count)_ |
| Device | |
| Excluded as internal traffic | _(must be no)_ |

Counts, one column per analytics system. Delete the last column if there is only one.

| Action | Sent | First-party system | Standard system |
| --- | --- | --- | --- |
| | | | |

## Ready to launch

Where an item does not apply, tick it and add the reason.

- [ ] Every primary action is in the arrival test.
- [ ] The four consent cases pass on a phone and a desktop.
- [ ] The tags belong to active accounts the client controls.
- [ ] Development and test traffic stays out of the production numbers.
- [ ] Every phone link matches the official number, in an automated test.
- [ ] No personal data, free text or sensitive topic appears in events, URLs or page titles.
- [ ] A named person will check weekly for a key event at zero, a gap between the systems,
      and visits that have events but no page view.

## Budgets and stop limits

Only for a site that runs ads. A stop limit is the spend at which a campaign with no results
is paused.

| Field | Value |
| --- | --- |
| Monthly cap | |

| Campaign | Daily budget | Start | End | Stop limit |
| --- | --- | --- | --- | --- |
| | | | _(date, or `none`)_ | |

## Ready for ads

Only for a site that runs ads.

- [ ] The client confirmed opening hours, open capacity and who answers enquiries.
- [ ] The ad schedule is in the client's local time, checked with one real daytime enquiry.
- [ ] Locations reach people in the area; networks nobody chose are off; exclusions are added.
- [ ] Automatic changes by the platform are off, bids are capped, no campaign is duplicated.
- [ ] Advertiser verification is complete and a backup payment method is on file.
- [ ] No ad or asset group is marked incomplete by the platform.
- [ ] A named person reviews spend no later than the day a stop limit can be reached.
- [ ] Every campaign was created paused, and the owner switches it on.
- [ ] Everyone with access uses the change log, including for changes made in a mobile app.
- [ ] The client records new customers by source, as totals. Clicks are not customers.
