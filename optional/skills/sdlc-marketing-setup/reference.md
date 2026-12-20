# Vendor notes for marketing setup

Read only the part for a vendor the project uses. Platforms change: open the source again
before relying on a line whose date is old.

## Google Ads (official help pages, read 2026-12-20)

| Fact | Source |
| --- | --- |
| The currency is permanent once the account is set up | https://support.google.com/google-ads/answer/9842104 |
| The time zone of a standard account cannot be changed. Google can reset a manager account's once, and only eastward | https://support.google.com/google-ads/answer/17006726 |
| An account that misses its advertiser verification deadline is paused, and the deadline cannot be extended | https://support.google.com/adspolicy/answer/15588490 |
| "Presence or interest" is the default location option and includes people who only showed interest in the place. "Presence" targets people who are in it or regularly there | https://support.google.com/google-ads/answer/1722038 |
| For most campaigns you pay at most 2 times the average daily budget in a day and 30.4 times in a month. Pay for Conversions campaigns, and Performance Max with pay-per-lead goals, have no daily limit | https://support.google.com/google-ads/answer/10486637 |
| An "Incomplete" Performance Max asset group lacks the minimum assets to serve | https://support.google.com/google-ads/answer/14143250 |
| The minimum Performance Max assets and sizes | https://support.google.com/google-ads/answer/14528220 |

So before launch: location set to Presence for a local business, and no Performance Max
asset group marked Incomplete.

Everything below is project experience, with no outside source.

## Google Ads settings

- Turn off search partners and the display network for a search campaign unless someone
  chose them. Turn off auto-apply recommendations.
- A site tag that belongs to a suspended or unrelated ad account blocks a launch.

## Google Tag Manager and GA4

- Load the container only. A separate GA4 script beside it counts page views twice.
- Turn off automatic detection of user-provided data unless it is approved in writing.
- Mark only real actions as key events, never `page_view`.

## Umami and other self-hosted analytics

- Give each analytics service its own unique internal name on a shared Docker network. Two
  services that answer to one name split the events between them, and nothing reports it.
- A first-party proxy checks the analytics server's answer and logs any event that was not
  stored. One that always answers "success" hides the loss.
- Keep proxy and analytics logs across deploys, for at least 30 days.
- Each week, look at the share of visits that have events but no page view. A rise means
  part of the traffic is being lost.

## Suggested event names

For a new site only: `phone_click`, `booking_click`, `lead_submit`, `whatsapp_click`,
`email_click`, `directions_click`, `cta_click`, `cta_impression`.

Placements from one fixed list, for example: `header`, `header_phone`, `mobile_menu`,
`mobile_book_bar`, `page_hero`, `page_body`, `footer_book`, `footer_phone`.
